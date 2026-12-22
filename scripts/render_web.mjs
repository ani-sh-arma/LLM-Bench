#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = path.resolve(SCRIPT_DIR, '..');

const MAX_ERRORS = 50;
const SETTLE_DELAY_MS = 350;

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
  --overwrite          Re-render even if web-report.json is ok and screenshots exist
  --allow-network      Allow external http:// and https:// requests (default: false)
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

async function isCachedRun(runDir) {
  const reportPath = path.join(runDir, 'web-report.json');
  if (!(await exists(reportPath))) {
    return false;
  }
  try {
    const raw = await fs.readFile(reportPath, 'utf8');
    const report = JSON.parse(raw);
    if (report?.ok !== true) {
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

async function discoverRuns(runsRoot, modelFilter, promptFilter) {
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
      const runDir = path.join(modelDir, prompt);
      const indexPath = path.join(runDir, 'index.html');
      if (await exists(indexPath)) {
        discovered.push({ model, prompt, runDir, indexPath });
      }
    }
  }

  return discovered;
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
  const runsRoot = path.join(ROOT_DIR, 'runs');

  const runs = await discoverRuns(runsRoot, values.model, values.prompt);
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
      let desktopMetrics = null;
      let mobileMetrics = null;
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
        screenshots: { ...SCREENSHOT_PATHS },
        error: runError,
      };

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
        console.log(
          `${label} -> PASS (${elapsedSec}s, ${totalErrors} errors, ${overflowLabel})`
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
