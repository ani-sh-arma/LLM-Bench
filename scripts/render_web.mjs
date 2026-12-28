#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = path.resolve(SCRIPT_DIR, '..');
const CHECKS_DIRS = [
  path.join(ROOT_DIR, 'checks'),
  path.join(ROOT_DIR, 'perturbations', 'checks'),
];

const MAX_ERRORS = 50;
const SETTLE_DELAY_MS = 350;
const INTERACTION_SETTLE_MS = 250;

const SCREENSHOT_PATHS = {
  desktop: 'screens/desktop.png',
  'desktop-full': 'screens/desktop-full.png',
  mobile: 'screens/mobile.png',
  'mobile-full': 'screens/mobile-full.png',
};

function printHelp() {
  console.log(`Usage: node scripts/render_web.mjs [options]

Options:
  --model <slug>       Render only this model under runs/<slug>
  --prompt <id>        Render only these prompt IDs (comma-separated)
  --subdir <name>      Optional run subdirectory (e.g. "repair") containing index.html
  --overwrite          Re-render even if web-report.json is ok and screenshots exist
  --allow-network      Allow external http(s):// and ws(s):// requests (default: false)
  --timeout <ms>       Navigation/screenshot timeout in milliseconds (default: 30000)
  -h, --help           Show this help message
`);
}

async function exists(targetPath) {
  try {
    await fs.access(targetPath);
    return true;
  } catch {
    return false;
  }
}

async function loadCheckSpec(promptId) {
  for (const dir of CHECKS_DIRS) {
    const checkPath = path.join(dir, `${promptId}.json`);
    if (await exists(checkPath)) {
      try {
        return JSON.parse(await fs.readFile(checkPath, 'utf8'));
      } catch {
        return null;
      }
    }
  }
  return null;
}

async function isCachedRun(runDir) {
  const reportPath = path.join(runDir, 'web-report.json');
  if (!(await exists(reportPath))) {
    return false;
  }
  try {
    const raw = await fs.readFile(reportPath, 'utf8');
    const report = JSON.parse(raw);
    if (report?.ok !== true || !report?.scores) {
      return false;
    }
    for (const relPath of Object.values(SCREENSHOT_PATHS)) {
      if (!(await exists(path.join(runDir, relPath)))) {
        return false;
      }
    }
    return true;
  } catch {
    return false;
  }
}

async function discoverRuns(runsRoot, modelFilter, promptFilter, subdir = null) {
  if (!(await exists(runsRoot))) {
    return [];
  }

  const promptSet = promptFilter
    ? new Set(
        promptFilter
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean)
      )
    : null;

  const modelEntries = await fs.readdir(runsRoot, { withFileTypes: true });
  const models = modelEntries
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .filter((name) => !modelFilter || name === modelFilter)
    .sort();

  const discovered = [];
  for (const model of models) {
    const modelDir = path.join(runsRoot, model);
    const promptEntries = await fs.readdir(modelDir, { withFileTypes: true });
    const prompts = promptEntries
      .filter((d) => d.isDirectory())
      .map((d) => d.name)
      .filter((name) => !promptSet || promptSet.has(name))
      .sort();

    for (const prompt of prompts) {
      const baseRunDir = path.join(modelDir, prompt);
      const runDir = subdir ? path.join(baseRunDir, subdir) : baseRunDir;
      const indexPath = path.join(runDir, 'index.html');
      if (await exists(indexPath)) {
        discovered.push({ model, prompt, runDir, indexPath });
      }
    }
  }

  return discovered;
}

async function readPageSnapshot(page) {
  return page.evaluate(() => {
    const bodyText = (document.body?.innerText || '').trim();
    const inputVals = Array.from(document.querySelectorAll('input, textarea, select'))
      .map((el) => {
        if (el.tagName === 'SELECT') {
          const opt = el.options[el.selectedIndex];
          return opt ? opt.textContent : el.value;
        }
        return el.value || '';
      })
      .filter(Boolean)
      .join(' ');
    const fullText = `${bodyText}\n${inputVals}`.trim();

    const controls = document.querySelectorAll(
      'button, input, select, textarea, [role="button"], [role="tab"], [role="switch"], summary, a[href]'
    ).length;
    const graphics = document.querySelectorAll('svg, canvas').length;

    const rootStyle = getComputedStyle(document.documentElement);
    const bodyStyle = document.body ? getComputedStyle(document.body) : null;
    const themeSig = JSON.stringify({
      htmlClass: document.documentElement.className,
      htmlTheme: document.documentElement.getAttribute('data-theme') || '',
      bodyClass: document.body?.className || '',
      bodyTheme: document.body?.getAttribute('data-theme') || '',
      htmlBg: rootStyle.backgroundColor,
      bodyBg: bodyStyle?.backgroundColor || '',
      bodyColor: bodyStyle?.color || '',
    });

    return {
      text: fullText,
      textLower: fullText.toLowerCase(),
      textLength: bodyText.length,
      controls,
      graphics,
      themeSig,
    };
  });
}

function evaluateTextCheck(check, snapshot) {
  const type = check.type;
  const patterns = Array.isArray(check.patterns) ? check.patterns.map((p) => String(p).toLowerCase()) : [];

  if (type === 'text_all') {
    const missing = patterns.filter((p) => !snapshot.textLower.includes(p));
    return {
      name: check.name || 'text_all',
      passed: missing.length === 0,
      detail: missing.length === 0 ? 'all matched' : `missing: ${missing.slice(0, 4).join(', ')}`,
    };
  }
  if (type === 'text_any') {
    const hit = patterns.find((p) => snapshot.textLower.includes(p));
    return {
      name: check.name || 'text_any',
      passed: Boolean(hit),
      detail: hit ? `matched "${hit}"` : `none found of: ${patterns.slice(0, 4).join(' | ')}`,
    };
  }
  if (type === 'text_absent') {
    const found = patterns.filter((p) => snapshot.textLower.includes(p));
    return {
      name: check.name || 'text_absent',
      passed: found.length === 0,
      detail: found.length === 0 ? 'absent as expected' : `still visible: ${found.slice(0, 3).join(', ')}`,
    };
  }
  if (type === 'min_controls') {
    const req = Number(check.count || 1);
    return {
      name: check.name || `min_controls(${req})`,
      passed: snapshot.controls >= req,
      detail: `found ${snapshot.controls} interactive controls (need >= ${req})`,
    };
  }
  if (type === 'has_graphics') {
    const req = Number(check.count || 1);
    return {
      name: check.name || `has_graphics(${req})`,
      passed: snapshot.graphics >= req,
      detail: `found ${snapshot.graphics} SVG/Canvas element(s) (need >= ${req})`,
    };
  }
  return { name: check.name || String(type), passed: false, detail: `unknown check type: ${type}` };
}

async function performWebAction(page, action) {
  const type = action?.type;

  if (type === 'click_text' || type === 'tap_text') {
    const patterns = (action.patterns || []).map((p) => String(p).toLowerCase());
    const ok = await page.evaluate((pats) => {
      const isVisible = (el) => {
        if (!el) return false;
        const style = getComputedStyle(el);
        if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) return false;
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      };
      const labelOf = (el) => {
        const parts = [
          el.innerText || '',
          el.textContent || '',
          el.getAttribute('aria-label') || '',
          el.getAttribute('title') || '',
          el.value || '',
        ];
        return parts.join(' ').replace(/\s+/g, ' ').trim().toLowerCase();
      };

      const priority = Array.from(
        document.querySelectorAll(
          'button, [role="button"], [role="tab"], [role="switch"], summary, a, label, input[type="button"], input[type="submit"], input[type="checkbox"], input[type="radio"]'
        )
      ).filter(isVisible);

      for (const pat of pats) {
        const exact = priority.find((el) => labelOf(el) === pat);
        if (exact) {
          exact.scrollIntoView({ block: 'center', inline: 'center' });
          exact.click();
          return `clicked exact "${pat}"`;
        }
        const sub = priority.find((el) => labelOf(el).includes(pat));
        if (sub) {
          sub.scrollIntoView({ block: 'center', inline: 'center' });
          sub.click();
          return `clicked "${pat}"`;
        }
      }

      // Fallback: smallest visible leaf/clickable element containing pattern
      const all = Array.from(document.querySelectorAll('div, span, li, td, p, h1, h2, h3, h4, svg')).filter(isVisible);
      for (const pat of pats) {
        const matches = all
          .filter((el) => {
            const t = (el.innerText || el.textContent || '').trim().toLowerCase();
            return t.includes(pat) && t.length <= Math.max(80, pat.length * 4);
          })
          .sort((a, b) => (a.innerText || '').length - (b.innerText || '').length);
        if (matches.length > 0) {
          matches[0].scrollIntoView({ block: 'center', inline: 'center' });
          matches[0].click();
          return `clicked fallback "${pat}"`;
        }
      }
      return null;
    }, patterns);
    return ok ? { acted: true, detail: ok } : { acted: false, detail: `no element matched: ${patterns.join(' | ')}` };
  }

  if (type === 'fill_input' || type === 'fill_and_submit') {
    const matchHint = action.match ? String(action.match).toLowerCase() : '';
    const idx = Number.isInteger(action.index) ? action.index : 0;
    const val = String(action.value ?? '');

    const filled = await page.evaluate(
      ({ hint, index, value }) => {
        const isVisible = (el) => {
          const style = getComputedStyle(el);
          if (style.display === 'none' || style.visibility === 'hidden') return false;
          const r = el.getBoundingClientRect();
          return r.width > 0 && r.height > 0;
        };
        const inputs = Array.from(
          document.querySelectorAll(
            'input:not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="button"]):not([type="submit"]):not([type="hidden"]), textarea'
          )
        ).filter(isVisible);
        if (inputs.length === 0) return null;

        let target = null;
        if (hint) {
          target = inputs.find((el) => {
            const id = el.id ? document.querySelector(`label[for="${CSS.escape(el.id)}"]`)?.textContent || '' : '';
            const parentLabel = el.closest('label')?.textContent || '';
            const blob = `${el.placeholder || ''} ${el.name || ''} ${el.id || ''} ${el.getAttribute('aria-label') || ''} ${id} ${parentLabel} ${el.value || ''}`.toLowerCase();
            return blob.includes(hint);
          });
        }
        if (!target) {
          target = inputs[Math.min(index, inputs.length - 1)];
        }
        target.scrollIntoView({ block: 'center' });
        target.focus();
        const proto = target.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
        const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
        if (setter) setter.call(target, value);
        else target.value = value;
        target.dispatchEvent(new Event('input', { bubbles: true }));
        target.dispatchEvent(new Event('change', { bubbles: true }));
        target.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, key: 'Enter' }));
        return `filled input with "${value.slice(0, 30)}"`;
      },
      { hint: matchHint, index: idx, value: val }
    );
    if (!filled) return { acted: false, detail: 'no visible text input found' };

    if (type === 'fill_and_submit') {
      await page.waitForTimeout(120);
      const submitPatterns = action.submit_patterns || ['Apply', 'Submit', 'Add', 'Save', 'Continue', 'Search'];
      const subRes = await performWebAction(page, { type: 'click_text', patterns: submitPatterns });
      if (!subRes.acted) {
        await page.keyboard.press('Enter').catch(() => {});
        return { acted: true, detail: `${filled}; pressed Enter` };
      }
      return { acted: true, detail: `${filled}; ${subRes.detail}` };
    }
    return { acted: true, detail: filled };
  }

  if (type === 'toggle_control') {
    const patterns = (action.patterns || []).map((p) => String(p).toLowerCase());
    const toggled = await page.evaluate((pats) => {
      const isVisible = (el) => {
        const style = getComputedStyle(el);
        if (style.display === 'none' || style.visibility === 'hidden') return false;
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      };
      const toggles = Array.from(
        document.querySelectorAll('input[type="checkbox"], [role="switch"]')
      ).filter(isVisible);
      if (toggles.length > 0) {
        let target = toggles[0];
        if (pats.length > 0) {
          const hit = toggles.find((el) => {
            const ctx = (el.closest('label, li, tr, div')?.innerText || el.getAttribute('aria-label') || '').toLowerCase();
            return pats.some((p) => ctx.includes(p));
          });
          if (hit) target = hit;
        }
        target.scrollIntoView({ block: 'center' });
        target.click();
        return 'toggled checkbox/switch';
      }
      return null;
    }, patterns);
    if (toggled) return { acted: true, detail: toggled };
    if (patterns.length > 0) {
      return performWebAction(page, { type: 'click_text', patterns });
    }
    return { acted: false, detail: 'no visible checkbox/switch found' };
  }

  if (type === 'adjust_slider') {
    const idx = Number.isInteger(action.index) ? action.index : 0;
    const fraction = Number.isFinite(Number(action.fraction)) ? Number(action.fraction) : 0.85;
    const moved = await page.evaluate(
      ({ index, frac }) => {
        const sliders = Array.from(document.querySelectorAll('input[type="range"]')).filter((el) => {
          const r = el.getBoundingClientRect();
          return r.width > 0 && r.height > 0;
        });
        if (sliders.length === 0) return null;
        const target = sliders[Math.min(index, sliders.length - 1)];
        const min = Number(target.min || 0);
        const max = Number(target.max || 100);
        const step = Number(target.step || 1);
        let next = min + (max - min) * frac;
        if (step > 0) next = Math.round(next / step) * step;
        if (Math.abs(next - Number(target.value)) < 1e-6) {
          next = Number(target.value) === max ? min : max;
        }
        const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value')?.set;
        if (setter) setter.call(target, String(next));
        else target.value = String(next);
        target.dispatchEvent(new Event('input', { bubbles: true }));
        target.dispatchEvent(new Event('change', { bubbles: true }));
        return `set slider to ${next}`;
      },
      { index: idx, frac: fraction }
    );
    return moved ? { acted: true, detail: moved } : { acted: false, detail: 'no visible range slider found' };
  }

  if (type === 'select_option') {
    const val = String(action.value || '').toLowerCase();
    const selected = await page.evaluate((wanted) => {
      const selects = Array.from(document.querySelectorAll('select'));
      for (const sel of selects) {
        const opt = Array.from(sel.options).find(
          (o) => o.value.toLowerCase().includes(wanted) || (o.textContent || '').toLowerCase().includes(wanted)
        );
        if (opt) {
          sel.value = opt.value;
          sel.dispatchEvent(new Event('input', { bubbles: true }));
          sel.dispatchEvent(new Event('change', { bubbles: true }));
          return `selected "${opt.textContent?.trim() || opt.value}"`;
        }
      }
      return null;
    }, val);
    return selected ? { acted: true, detail: selected } : { acted: false, detail: `no <select> option matched "${val}"` };
  }

  return { acted: false, detail: `unsupported action type: ${type}` };
}

function evaluateProbeExpect(expectSpec, before, after) {
  const type = expectSpec?.type;
  const patterns = (expectSpec?.patterns || []).map((p) => String(p).toLowerCase());

  if (type === 'text_any') {
    const hit = patterns.find((p) => after.textLower.includes(p));
    return {
      passed: Boolean(hit),
      detail: hit ? `found "${hit}"` : `none found of: ${patterns.slice(0, 4).join(' | ')}`,
    };
  }
  if (type === 'text_all') {
    const missing = patterns.filter((p) => !after.textLower.includes(p));
    return {
      passed: missing.length === 0,
      detail: missing.length === 0 ? 'all matched' : `missing: ${missing.slice(0, 4).join(', ')}`,
    };
  }
  if (type === 'text_absent') {
    const still = patterns.filter((p) => after.textLower.includes(p));
    return {
      passed: still.length === 0,
      detail: still.length === 0 ? 'removed/hidden as expected' : `still visible: ${still.slice(0, 3).join(', ')}`,
    };
  }
  if (type === 'text_changed' || type === 'dom_changed') {
    const changed = after.text !== before.text || after.themeSig !== before.themeSig;
    return {
      passed: changed,
      detail: changed ? 'visible state updated' : 'no visible state change detected',
    };
  }
  if (type === 'theme_changed') {
    const changed = after.themeSig !== before.themeSig;
    return {
      passed: changed,
      detail: changed ? 'theme/colors updated' : 'no theme/background change detected',
    };
  }
  return { passed: false, detail: `unknown expect type: ${type}` };
}

async function runWebCheckSuite({ context, fileUrl, checkSpec, allowNetwork, timeout }) {
  const initialResults = [];
  const probeResults = [];
  const interactionErrors = [];
  let uiMetrics = { textLength: 0, controls: 0, graphics: 0 };

  async function openFreshPage() {
    const page = await context.newPage();
    const blockedSet = new WeakSet();
    page.on('dialog', (d) => d.dismiss().catch(() => {}));
    page.on('pageerror', (err) => interactionErrors.push(String(err?.message || err)));
    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        const txt = msg.text().trim();
        if (txt && !txt.includes('ERR_BLOCKED_BY_CLIENT')) {
          interactionErrors.push(txt);
        }
      }
    });
    if (!allowNetwork) {
      await page.route(/^(https?|wss?):\/\//i, async (route) => {
        blockedSet.add(route.request());
        await route.abort('blockedbyclient');
      });
    }
    await page.goto(fileUrl, { waitUntil: 'load', timeout });
    await page.waitForTimeout(SETTLE_DELAY_MS);
    return page;
  }

  let page = await openFreshPage();
  try {
    const initialSnap = await readPageSnapshot(page);
    uiMetrics = {
      textLength: initialSnap.textLength,
      controls: initialSnap.controls,
      graphics: initialSnap.graphics,
    };

    if (checkSpec && Array.isArray(checkSpec.initial_checks)) {
      for (const chk of checkSpec.initial_checks) {
        initialResults.push(evaluateTextCheck(chk, initialSnap));
      }
    }

    if (checkSpec && Array.isArray(checkSpec.logic_probes)) {
      for (const probe of checkSpec.logic_probes) {
        if (probe.reset) {
          await page.close();
          page = await openFreshPage();
        }
        const before = await readPageSnapshot(page);
        const errBefore = interactionErrors.length;
        const act = await performWebAction(page, probe.action);
        await page.waitForTimeout(INTERACTION_SETTLE_MS);
        const after = await readPageSnapshot(page);
        const newErrs = interactionErrors.slice(errBefore);

        if (!act.acted) {
          probeResults.push({
            name: probe.name || 'probe',
            passed: false,
            detail: `action failed: ${act.detail}`,
          });
          continue;
        }
        const exp = evaluateProbeExpect(probe.expect, before, after);
        const errNote = newErrs.length > 0 ? ` (+${newErrs.length} runtime err)` : '';
        probeResults.push({
          name: probe.name || 'probe',
          passed: exp.passed && newErrs.length === 0,
          detail: `${act.detail} -> ${exp.detail}${errNote}`,
        });
      }
    }
  } finally {
    await page.close().catch(() => {});
  }

  return { initialResults, probeResults, uiMetrics, interactionErrors };
}

function computeWebScores({ ok, report, initialResults, probeResults, uiMetrics, desktopShotBytes, interactionErrors }) {
  if (!ok) {
    return {
      build: 0,
      ui: 0,
      logic: 0,
      total: 0,
      initial_passed: 0,
      initial_total: initialResults.length,
      probes_passed: 0,
      probes_total: probeResults.length,
    };
  }

  // Build score (0-20): 10 for load/render + 10 for zero console/page errors
  const errCount = (report.consoleErrors?.length || 0) + (report.pageErrors?.length || 0);
  const build = 10 + Math.max(0, 10 - errCount * 3);

  // UI score (0-30):
  //   10 pts: zero overflow (5 desktop + 5 mobile)
  //    5 pts: zero blocked net & zero failed reqs & zero broken images
  //    5 pts: visual non-blank & richness (PNG > 4KB and text > 40 chars)
  //   10 pts: initial_checks pass ratio
  const dOv = Boolean(report.viewports?.desktop?.horizontalOverflow);
  const mOv = Boolean(report.viewports?.mobile?.horizontalOverflow);
  const overflowPts = (dOv ? 0 : 5) + (mOv ? 0 : 5);

  const assetIssues =
    (report.blockedRequests?.length || 0) +
    (report.failedRequests?.length || 0) +
    (report.brokenImages || 0);
  const assetPts = assetIssues === 0 ? 5 : Math.max(0, 5 - assetIssues * 2);

  const nonBlankPts = desktopShotBytes > 4096 && (uiMetrics?.textLength || 0) > 40 ? 5 : 0;

  const initTotal = initialResults.length;
  const initPassed = initialResults.filter((r) => r.passed).length;
  const initPts = initTotal > 0 ? Math.round((10 * initPassed) / initTotal) : 10;

  const ui = Math.min(30, overflowPts + assetPts + nonBlankPts + initPts);

  // Logic score (0-50): probe pass ratio minus runtime error penalty
  const probeTotal = probeResults.length;
  const probePassed = probeResults.filter((r) => r.passed).length;
  const rawLogic = probeTotal > 0 ? Math.round((50 * probePassed) / probeTotal) : 0;
  const penalty = interactionErrors.length > 0 ? Math.min(15, interactionErrors.length * 5) : 0;
  const logic = Math.max(0, rawLogic - penalty);

  return {
    build,
    ui,
    logic,
    total: build + ui + logic,
    initial_passed: initPassed,
    initial_total: initTotal,
    probes_passed: probePassed,
    probes_total: probeTotal,
  };
}

async function captureViewport({
  context,
  fileUrl,
  viewportName,
  viewportSize,
  screensDir,
  allowNetwork,
  timeout,
  diagnostics,
}) {
  const page = await context.newPage();
  const blockedRequests = new WeakSet();

  page.on('dialog', (dialog) => {
    dialog.dismiss().catch(() => {});
  });

  page.on('console', (msg) => {
    if (msg.type() === 'error' && diagnostics.consoleErrors.size < MAX_ERRORS) {
      const text = msg.text().trim();
      if (text && !text.includes('ERR_BLOCKED_BY_CLIENT')) {
        diagnostics.consoleErrors.add(text);
      }
    }
  });

  page.on('pageerror', (err) => {
    if (diagnostics.pageErrors.size < MAX_ERRORS) {
      const text = (err?.stack || err?.message || String(err)).trim();
      if (text) {
        diagnostics.pageErrors.add(text);
      }
    }
  });

  page.on('requestfailed', (request) => {
    if (blockedRequests.has(request)) {
      return;
    }
    const failureText = request.failure()?.errorText || 'failed';
    diagnostics.failedRequests.add(`${request.url()} (${failureText})`);
  });

  if (!allowNetwork) {
    await page.route(/^(https?|wss?):\/\//i, async (route) => {
      const request = route.request();
      blockedRequests.add(request);
      diagnostics.blockedRequests.add(request.url());
      await route.abort('blockedbyclient');
    });
  }

  try {
    await page.goto(fileUrl, { waitUntil: 'load', timeout });
    await page.waitForTimeout(SETTLE_DELAY_MS);

    const metrics = await page.evaluate((vp) => {
      const docEl = document.documentElement;
      const body = document.body;
      const scrollWidth = Math.max(
        docEl ? docEl.scrollWidth : 0,
        body ? body.scrollWidth : 0,
        vp.width
      );
      const scrollHeight = Math.max(
        docEl ? docEl.scrollHeight : 0,
        body ? body.scrollHeight : 0
      );
      const overflowPx = Math.max(0, scrollWidth - vp.width);
      const horizontalOverflow = overflowPx > 1;
      const brokenImages = Array.from(document.querySelectorAll('img')).filter(
        (img) => !img.complete || img.naturalWidth === 0
      ).length;

      // Built-in WCAG 2.1 Accessibility & Semantic Audit
      const parseRgba = (str) => {
        const m = String(str || '').match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/i);
        if (!m) return null;
        return { r: Number(m[1]), g: Number(m[2]), b: Number(m[3]), a: m[4] === undefined ? 1 : Number(m[4]) };
      };
      const relLum = ({ r, g, b }) => {
        const lin = [r, g, b].map((c) => {
          const s = c / 255;
          return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
        });
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
      };
      const contrastRatio = (fg, bg) => {
        const l1 = relLum(fg);
        const l2 = relLum(bg);
        return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
      };
      const effectiveBg = (el) => {
        let cur = el;
        while (cur && cur !== document) {
          const c = parseRgba(getComputedStyle(cur).backgroundColor);
          if (c && c.a > 0.85) return c;
          cur = cur.parentElement;
        }
        return { r: 255, g: 255, b: 255, a: 1 };
      };

      const hasLang = Boolean((document.documentElement.getAttribute('lang') || '').trim());
      const hasTitle = Boolean((document.title || '').trim());
      const hasMainLandmark = Boolean(document.querySelector('main, [role="main"]'));
      const hasHeading = Boolean(document.querySelector('h1, h2'));

      const missingAlt = Array.from(document.querySelectorAll('img')).filter(
        (img) => img.getAttribute('alt') === null
      ).length;

      const unlabeledInputs = Array.from(
        document.querySelectorAll('input:not([type="hidden"]):not([type="button"]):not([type="submit"]), select, textarea')
      ).filter((el) => {
        const id = el.id;
        const hasFor = id ? Boolean(document.querySelector(`label[for="${CSS.escape(id)}"]`)) : false;
        const hasWrap = Boolean(el.closest('label'));
        const hasAria = Boolean(el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.getAttribute('title'));
        return !(hasFor || hasWrap || hasAria);
      }).length;

      const unlabeledButtons = Array.from(
        document.querySelectorAll('button, a[href], [role="button"]')
      ).filter((el) => {
        const txt = (el.innerText || el.textContent || '').trim();
        const aria = (el.getAttribute('aria-label') || el.getAttribute('title') || '').trim();
        return !txt && !aria;
      }).length;

      const idSeen = new Set();
      let duplicateIds = 0;
      document.querySelectorAll('[id]').forEach((el) => {
        const id = el.id;
        if (!id) return;
        if (idSeen.has(id)) duplicateIds++;
        else idSeen.add(id);
      });

      let lowContrastCount = 0;
      const textEls = Array.from(document.querySelectorAll('h1,h2,h3,h4,p,span,a,button,label,td,th,li')).slice(0, 80);
      for (const el of textEls) {
        const st = getComputedStyle(el);
        if (st.display === 'none' || st.visibility === 'hidden' || Number(st.opacity) < 0.2) continue;
        const ownText = Array.from(el.childNodes)
          .filter((n) => n.nodeType === 3)
          .map((n) => n.textContent.trim())
          .join('');
        if (!ownText) continue;
        const fg = parseRgba(st.color);
        const bg = effectiveBg(el);
        if (!fg || !bg || fg.a < 0.5) continue;
        const fontSize = parseFloat(st.fontSize) || 14;
        const isBold = Number(st.fontWeight) >= 700 || st.fontWeight === 'bold';
        const isLarge = fontSize >= 24 || (fontSize >= 18.66 && isBold);
        const minRatio = isLarge ? 3.0 : 4.5;
        if (contrastRatio(fg, bg) < minRatio) {
          lowContrastCount++;
        }
      }

      const a11yIssues = [];
      let a11yScore = 100;
      if (!hasLang) { a11yScore -= 8; a11yIssues.push('Missing <html lang>'); }
      if (!hasTitle) { a11yScore -= 5; a11yIssues.push('Missing <title>'); }
      if (!hasMainLandmark) { a11yScore -= 10; a11yIssues.push('Missing <main> landmark'); }
      if (!hasHeading) { a11yScore -= 7; a11yIssues.push('Missing <h1>/<h2> heading'); }
      if (missingAlt > 0) { a11yScore -= Math.min(15, missingAlt * 5); a11yIssues.push(`${missingAlt} <img> missing alt`); }
      if (unlabeledInputs > 0) { a11yScore -= Math.min(20, unlabeledInputs * 6); a11yIssues.push(`${unlabeledInputs} unlabeled form control(s)`); }
      if (unlabeledButtons > 0) { a11yScore -= Math.min(15, unlabeledButtons * 5); a11yIssues.push(`${unlabeledButtons} unlabeled button/link(s)`); }
      if (duplicateIds > 0) { a11yScore -= Math.min(10, duplicateIds * 5); a11yIssues.push(`${duplicateIds} duplicate id(s)`); }
      if (lowContrastCount > 0) { a11yScore -= Math.min(20, lowContrastCount * 4); a11yIssues.push(`${lowContrastCount} low-contrast text sample(s)`); }

      return {
        viewport: {
          width: vp.width,
          height: vp.height,
          scrollWidth,
          scrollHeight,
          horizontalOverflow,
          overflowPx,
        },
        brokenImages,
        a11y: {
          score: Math.max(0, a11yScore),
          hasLang,
          hasTitle,
          hasMainLandmark,
          hasHeading,
          missingAlt,
          unlabeledInputs,
          unlabeledButtons,
          duplicateIds,
          lowContrastCount,
          issues: a11yIssues,
        },
      };
    }, viewportSize);

    const baseShot = path.join(screensDir, `${viewportName}.png`);
    const fullShot = path.join(screensDir, `${viewportName}-full.png`);

    await page.screenshot({ path: baseShot, fullPage: false, timeout });
    await page.screenshot({ path: fullShot, fullPage: true, timeout });

    return metrics;
  } finally {
    await page.close();
  }
}

async function main() {
  let values;
  try {
    ({ values } = parseArgs({
      options: {
        model: { type: 'string' },
        prompt: { type: 'string' },
        subdir: { type: 'string' },
        overwrite: { type: 'boolean', default: false },
        'allow-network': { type: 'boolean', default: false },
        timeout: { type: 'string', default: '30000' },
        help: { type: 'boolean', short: 'h', default: false },
      },
      strict: true,
    }));
  } catch (err) {
    console.error(`Argument error: ${err.message}`);
    printHelp();
    process.exit(1);
  }

  if (values.help) {
    printHelp();
    return;
  }

  const timeout = Number.parseInt(values.timeout, 10);
  if (!Number.isFinite(timeout) || timeout <= 0) {
    console.error(`Invalid --timeout value: ${values.timeout}`);
    process.exit(1);
  }

  const allowNetwork = Boolean(values['allow-network']);
  const overwrite = Boolean(values.overwrite);
  const subdir = values.subdir ? String(values.subdir).trim() : null;
  const runsRoot = path.join(ROOT_DIR, 'runs');

  const runs = await discoverRuns(runsRoot, values.model, values.prompt, subdir);
  if (runs.length === 0) {
    console.log('No matching web runs (with index.html) found under runs/.');
    return;
  }

  let chromium;
  try {
    ({ chromium } = await import('playwright'));
  } catch {
    console.error(
      'Missing dependency "playwright". Run `npm run setup:web` to install Playwright and Chromium.'
    );
    process.exit(1);
  }

  let browser;
  try {
    browser = await chromium.launch({ headless: true });
  } catch (err) {
    console.error(
      `Failed to launch Chromium (${err?.message || err}). Run \`npm run setup:web\` to install the Chromium binary.`
    );
    process.exit(1);
  }

  let passed = 0;
  let failed = 0;
  let skipped = 0;

  try {
    for (let i = 0; i < runs.length; i++) {
      const run = runs[i];
      const label = `[${i + 1}/${runs.length}] ${run.model}/${run.prompt}`;

      if (!overwrite && (await isCachedRun(run.runDir))) {
        skipped++;
        console.log(`${label} -> SKIP (already rendered)`);
        continue;
      }

      const startMs = Date.now();
      const screensDir = path.join(run.runDir, 'screens');
      await fs.mkdir(screensDir, { recursive: true });

      const diagnostics = {
        consoleErrors: new Set(),
        pageErrors: new Set(),
        blockedRequests: new Set(),
        failedRequests: new Set(),
      };

      const fileUrl = pathToFileURL(run.indexPath).href;
      const checkSpec = await loadCheckSpec(run.prompt);
      let desktopMetrics = null;
      let mobileMetrics = null;
      let checkSummary = {
        initialResults: [],
        probeResults: [],
        uiMetrics: { textLength: 0, controls: 0, graphics: 0 },
        interactionErrors: [],
      };
      let runError = null;
      let ok = false;

      const desktopContext = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        deviceScaleFactor: 1,
      });
      const mobileContext = await browser.newContext({
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 2,
        isMobile: true,
        hasTouch: true,
      });

      try {
        desktopMetrics = await captureViewport({
          context: desktopContext,
          fileUrl,
          viewportName: 'desktop',
          viewportSize: { width: 1440, height: 900 },
          screensDir,
          allowNetwork,
          timeout,
          diagnostics,
        });

        mobileMetrics = await captureViewport({
          context: mobileContext,
          fileUrl,
          viewportName: 'mobile',
          viewportSize: { width: 390, height: 844 },
          screensDir,
          allowNetwork,
          timeout,
          diagnostics,
        });

        checkSummary = await runWebCheckSuite({
          context: desktopContext,
          fileUrl,
          checkSpec,
          allowNetwork,
          timeout,
        });

        ok = true;
      } catch (err) {
        ok = false;
        runError = String(err);
      } finally {
        await desktopContext.close().catch(() => {});
        await mobileContext.close().catch(() => {});
      }

      const renderMs = Date.now() - startMs;
      const brokenImages = Math.max(
        desktopMetrics?.brokenImages ?? 0,
        mobileMetrics?.brokenImages ?? 0
      );

      let desktopShotBytes = 0;
      try {
        const st = await fs.stat(path.join(screensDir, 'desktop.png'));
        desktopShotBytes = st.size;
      } catch {
        desktopShotBytes = 0;
      }

      const report = {
        ok,
        render_ms: renderMs,
        viewports: {
          desktop: desktopMetrics?.viewport ?? null,
          mobile: mobileMetrics?.viewport ?? null,
        },
        consoleErrors: Array.from(diagnostics.consoleErrors),
        pageErrors: Array.from(diagnostics.pageErrors),
        blockedRequests: Array.from(diagnostics.blockedRequests),
        failedRequests: Array.from(diagnostics.failedRequests),
        brokenImages,
        a11y: desktopMetrics?.a11y ?? null,
        screenshots: { ...SCREENSHOT_PATHS },
        checks: {
          initial: checkSummary.initialResults,
          probes: checkSummary.probeResults,
          ui_metrics: checkSummary.uiMetrics,
          interaction_errors: checkSummary.interactionErrors.slice(0, 20),
        },
        scores: null,
        error: runError,
      };

      report.scores = computeWebScores({
        ok,
        report,
        initialResults: checkSummary.initialResults,
        probeResults: checkSummary.probeResults,
        uiMetrics: checkSummary.uiMetrics,
        desktopShotBytes,
        interactionErrors: checkSummary.interactionErrors,
      });

      await fs.writeFile(
        path.join(run.runDir, 'web-report.json'),
        `${JSON.stringify(report, null, 2)}\n`,
        'utf8'
      );

      const elapsedSec = (renderMs / 1000).toFixed(1);
      const totalErrors =
        report.consoleErrors.length + report.pageErrors.length;
      const hasOverflow =
        Boolean(report.viewports.desktop?.horizontalOverflow) ||
        Boolean(report.viewports.mobile?.horizontalOverflow);
      const overflowLabel = hasOverflow ? 'overflow' : 'no overflow';

      if (ok) {
        passed++;
        const s = report.scores;
        console.log(
          `${label} -> PASS (${elapsedSec}s, score ${s.total}/100 [B:${s.build} U:${s.ui} L:${s.logic}], probes ${s.probes_passed}/${s.probes_total}, ${totalErrors} err, ${overflowLabel})`
        );
      } else {
        failed++;
        console.log(`${label} -> FAIL (${elapsedSec}s, ${runError})`);
      }
    }
  } finally {
    await browser.close().catch(() => {});
  }

  console.log(
    `Done: ${passed} passed, ${failed} failed, ${skipped} skipped (${runs.length} total).`
  );
  if (failed > 0) {
    process.exitCode = 1;
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
