import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' show Offset, Size;

import 'package:flutter/material.dart';
import 'package:flutter/painting.dart' show debugDisableShadows;
import 'package:flutter/services.dart';
import 'package:flutter_runner/main.dart' as app;
import 'package:flutter_test/flutter_test.dart';

Future<void> _loadFontFamily(String family, List<String> paths) async {
  final loader = FontLoader(family);
  var hasAnyFont = false;

  for (final path in paths) {
    final file = File(path);
    if (!file.existsSync()) {
      continue;
    }
    final bytes = await file.readAsBytes();
    loader.addFont(Future<ByteData>.value(ByteData.sublistView(bytes)));
    hasAnyFont = true;
  }

  if (hasAnyFont) {
    await loader.load();
  }
}

Future<void> _renderGolden(
  WidgetTester tester, {
  required Size size,
  required double devicePixelRatio,
  required String goldenPath,
}) async {
  tester.view.physicalSize = size * devicePixelRatio;
  tester.view.devicePixelRatio = devicePixelRatio;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);

  final originalDisableShadows = debugDisableShadows;
  debugDisableShadows = false;
  final originalOnError = FlutterError.onError;
  FlutterError.onError = (FlutterErrorDetails details) {
    final singleLine = details
        .exceptionAsString()
        .replaceAll(RegExp(r'[\r\n]+'), ' ')
        .trim();
    // ignore: avoid_print
    print('BENCH_FLUTTER_ERROR: $singleLine');
  };

  try {
    // Allow models that omit `const` on BenchApp without failing compilation.
    // ignore: prefer_const_constructors
    await tester.pumpWidget(app.BenchApp());
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));

    await expectLater(
      find.byType(app.BenchApp),
      matchesGoldenFile(goldenPath),
    );
  } finally {
    FlutterError.onError = originalOnError;
    debugDisableShadows = originalDisableShadows;
  }
}

class _TreeSnapshot {
  _TreeSnapshot({
    required this.text,
    required this.controls,
    required this.graphics,
    required this.themeSig,
  });

  final String text;
  final int controls;
  final int graphics;
  final String themeSig;

  String get textLower => text.toLowerCase();
}

_TreeSnapshot _collectSnapshot(WidgetTester tester) {
  final buffer = StringBuffer();
  var controls = 0;
  var graphics = 0;
  String? themeSig;

  for (final element in tester.allElements) {
    final widget = element.widget;
    if (widget is Text) {
      if (widget.data != null && widget.data!.trim().isNotEmpty) {
        buffer.writeln(widget.data!.trim());
      } else if (widget.textSpan != null) {
        final plain = widget.textSpan!.toPlainText().trim();
        if (plain.isNotEmpty) buffer.writeln(plain);
      }
    } else if (widget is RichText) {
      final plain = widget.text.toPlainText().trim();
      if (plain.isNotEmpty) buffer.writeln(plain);
    } else if (widget is EditableText) {
      final val = widget.controller.text.trim();
      if (val.isNotEmpty) buffer.writeln(val);
    } else if (widget is CustomPaint) {
      if (widget.painter != null || widget.foregroundPainter != null) {
        graphics++;
      }
    }

    if (widget is ButtonStyleButton ||
        widget is IconButton ||
        widget is FloatingActionButton ||
        widget is Switch ||
        widget is Checkbox ||
        widget is Radio ||
        widget is Slider ||
        widget is ChoiceChip ||
        widget is FilterChip ||
        widget is ActionChip ||
        widget is InputChip ||
        widget is TextField ||
        widget is Tab ||
        widget is NavigationDestination ||
        widget is InkWell ||
        widget is GestureDetector) {
      controls++;
    }

    if (themeSig == null && widget is Scaffold) {
      final theme = Theme.of(element);
      themeSig =
          '${theme.brightness.name}|${theme.colorScheme.surface.toARGB32()}|${theme.colorScheme.primary.toARGB32()}|${widget.backgroundColor?.toARGB32() ?? 0}';
    }
  }

  return _TreeSnapshot(
    text: buffer.toString().trim(),
    controls: controls,
    graphics: graphics,
    themeSig: themeSig ?? 'none',
  );
}

Map<String, dynamic> _evalCheck(
  Map<String, dynamic> check,
  _TreeSnapshot snap,
) {
  final name = (check['name'] ?? check['type'] ?? 'check').toString();
  final type = (check['type'] ?? '').toString();
  final patterns = ((check['patterns'] as List?) ?? const [])
      .map((e) => e.toString().toLowerCase())
      .toList();

  if (type == 'text_all') {
    final missing = patterns.where((p) => !snap.textLower.contains(p)).toList();
    return {
      'name': name,
      'passed': missing.isEmpty,
      'detail': missing.isEmpty
          ? 'all matched'
          : 'missing: ${missing.take(4).join(', ')}',
    };
  }
  if (type == 'text_any') {
    final hit = patterns.cast<String?>().firstWhere(
          (p) => p != null && snap.textLower.contains(p),
          orElse: () => null,
        );
    return {
      'name': name,
      'passed': hit != null,
      'detail': hit != null
          ? 'matched "$hit"'
          : 'none found of: ${patterns.take(4).join(' | ')}',
    };
  }
  if (type == 'text_absent') {
    final found = patterns.where((p) => snap.textLower.contains(p)).toList();
    return {
      'name': name,
      'passed': found.isEmpty,
      'detail': found.isEmpty
          ? 'absent as expected'
          : 'still visible: ${found.take(3).join(', ')}',
    };
  }
  if (type == 'min_controls') {
    final req = (check['count'] as num?)?.toInt() ?? 1;
    return {
      'name': name,
      'passed': snap.controls >= req,
      'detail': 'found ${snap.controls} controls (need >= $req)',
    };
  }
  if (type == 'has_graphics') {
    final req = (check['count'] as num?)?.toInt() ?? 1;
    return {
      'name': name,
      'passed': snap.graphics >= req,
      'detail': 'found ${snap.graphics} CustomPaint(s) (need >= $req)',
    };
  }
  return {'name': name, 'passed': false, 'detail': 'unknown check type: $type'};
}

Future<bool> _safeTap(WidgetTester tester, Finder finder) async {
  if (finder.evaluate().isEmpty) return false;
  final target = finder.first;
  try {
    await tester.ensureVisible(target);
    await tester.pump();
  } catch (_) {}
  try {
    await tester.tap(target, warnIfMissed: false);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 300));
    return true;
  } catch (_) {
    return false;
  }
}

Finder _findTextCaseInsensitive(String needle) {
  final lower = needle.toLowerCase();
  return find.byWidgetPredicate((widget) {
    if (widget is Text) {
      final t = (widget.data ?? widget.textSpan?.toPlainText() ?? '').toLowerCase();
      return t.contains(lower);
    }
    if (widget is RichText) {
      return widget.text.toPlainText().toLowerCase().contains(lower);
    }
    if (widget is Tooltip && widget.message != null) {
      return widget.message!.toLowerCase().contains(lower);
    }
    return false;
  });
}

Future<String?> _performFlutterAction(
  WidgetTester tester,
  Map<String, dynamic> action,
) async {
  final type = (action['type'] ?? '').toString();

  if (type == 'click_text' || type == 'tap_text') {
    final patterns = ((action['patterns'] as List?) ?? const [])
        .map((e) => e.toString())
        .toList();
    for (final pat in patterns) {
      final exact = find.byWidgetPredicate((w) {
        if (w is Text) {
          final t = (w.data ?? w.textSpan?.toPlainText() ?? '').trim().toLowerCase();
          return t == pat.toLowerCase();
        }
        return false;
      });
      if (await _safeTap(tester, exact)) {
        return 'tapped exact "$pat"';
      }
      final sub = _findTextCaseInsensitive(pat);
      if (await _safeTap(tester, sub)) {
        return 'tapped "$pat"';
      }
    }
    return null;
  }

  if (type == 'fill_input' || type == 'fill_and_submit') {
    final matchHint = (action['match'] ?? '').toString().toLowerCase();
    final idx = (action['index'] as num?)?.toInt() ?? 0;
    final val = (action['value'] ?? '').toString();

    final fields = find.byType(TextField);
    final elements = fields.evaluate().toList();
    if (elements.isEmpty) return null;

    Finder targetFinder = fields.at(idx < elements.length ? idx : elements.length - 1);
    if (matchHint.isNotEmpty) {
      for (var i = 0; i < elements.length; i++) {
        final tf = elements[i].widget as TextField;
        final dec = tf.decoration;
        final blob =
            '${dec?.labelText ?? ''} ${dec?.hintText ?? ''} ${dec?.helperText ?? ''} ${tf.controller?.text ?? ''}'
                .toLowerCase();
        if (blob.contains(matchHint)) {
          targetFinder = fields.at(i);
          break;
        }
      }
    }

    try {
      await tester.ensureVisible(targetFinder);
      await tester.pump();
    } catch (_) {}
    await tester.enterText(targetFinder, val);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 250));

    if (type == 'fill_and_submit') {
      final submitPats = ((action['submit_patterns'] as List?) ??
              const ['Apply', 'Submit', 'Add', 'Save', 'Continue', 'Create'])
          .map((e) => e.toString())
          .toList();
      final tapped = await _performFlutterAction(
        tester,
        {'type': 'click_text', 'patterns': submitPats},
      );
      if (tapped != null) {
        return 'entered "$val"; $tapped';
      }
      await tester.testTextInput.receiveAction(TextInputAction.done);
      await tester.pump(const Duration(milliseconds: 250));
      return 'entered "$val"; submitted';
    }
    return 'entered "$val"';
  }

  if (type == 'toggle_control') {
    final switches = find.byType(Switch);
    if (await _safeTap(tester, switches)) return 'toggled Switch';
    final checks = find.byType(Checkbox);
    if (await _safeTap(tester, checks)) return 'toggled Checkbox';
    final patterns = ((action['patterns'] as List?) ?? const [])
        .map((e) => e.toString())
        .toList();
    if (patterns.isNotEmpty) {
      return _performFlutterAction(
        tester,
        {'type': 'click_text', 'patterns': patterns},
      );
    }
    final iconBtns = find.byType(IconButton);
    if (await _safeTap(tester, iconBtns)) return 'tapped IconButton';
    return null;
  }

  if (type == 'adjust_slider') {
    final sliders = find.byType(Slider);
    final elems = sliders.evaluate().toList();
    if (elems.isEmpty) return null;
    final idx = (action['index'] as num?)?.toInt() ?? 0;
    final target = sliders.at(idx < elems.length ? idx : elems.length - 1);
    final frac = ((action['fraction'] as num?)?.toDouble() ?? 0.85).clamp(0.0, 1.0);
    try {
      await tester.ensureVisible(target);
      await tester.pump();
    } catch (_) {}
    final rect = tester.getRect(target);
    // Account for Material Slider's standard ~24dp horizontal thumb overlay padding so 0.0 hits min and 1.0 hits max.
    final pad = (rect.width * 0.08).clamp(16.0, 24.0);
    final usable = (rect.width - pad * 2).clamp(1.0, rect.width);
    final tapPoint = Offset(rect.left + pad + usable * frac, rect.center.dy);
    await tester.tapAt(tapPoint);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 300));
    return 'tapped slider at ${(frac * 100).round()}%';
  }

  return null;
}

Map<String, dynamic> _evalExpect(
  Map<String, dynamic> expectSpec,
  _TreeSnapshot before,
  _TreeSnapshot after,
) {
  final type = (expectSpec['type'] ?? '').toString();
  final patterns = ((expectSpec['patterns'] as List?) ?? const [])
      .map((e) => e.toString().toLowerCase())
      .toList();

  if (type == 'text_any') {
    final hit = patterns.cast<String?>().firstWhere(
          (p) => p != null && after.textLower.contains(p),
          orElse: () => null,
        );
    return {
      'passed': hit != null,
      'detail': hit != null
          ? 'found "$hit"'
          : 'none found of: ${patterns.take(4).join(' | ')}',
    };
  }
  if (type == 'text_all') {
    final missing = patterns.where((p) => !after.textLower.contains(p)).toList();
    return {
      'passed': missing.isEmpty,
      'detail': missing.isEmpty
          ? 'all matched'
          : 'missing: ${missing.take(4).join(', ')}',
    };
  }
  if (type == 'text_absent') {
    final still = patterns.where((p) => after.textLower.contains(p)).toList();
    return {
      'passed': still.isEmpty,
      'detail': still.isEmpty
          ? 'removed/hidden as expected'
          : 'still visible: ${still.take(3).join(', ')}',
    };
  }
  if (type == 'text_changed' || type == 'dom_changed') {
    final changed = after.text != before.text || after.themeSig != before.themeSig;
    return {
      'passed': changed,
      'detail': changed ? 'widget state updated' : 'no visible state change',
    };
  }
  if (type == 'theme_changed') {
    final changed = after.themeSig != before.themeSig;
    return {
      'passed': changed,
      'detail': changed ? 'theme brightness/colors updated' : 'no theme change detected',
    };
  }
  return {'passed': false, 'detail': 'unknown expect type: $type'};
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    await _loadFontFamily('Roboto', const [
      'assets/fonts/Roboto-Regular.ttf',
      'assets/fonts/Roboto-Medium.ttf',
      'assets/fonts/Roboto-Bold.ttf',
      'assets/fonts/Roboto-Light.ttf',
      'assets/fonts/Roboto-Italic.ttf',
      'assets/fonts/Roboto-BoldItalic.ttf',
    ]);
    await _loadFontFamily('MaterialIcons', const [
      'assets/fonts/MaterialIcons-Regular.otf',
    ]);
    await _loadFontFamily('packages/cupertino_icons/CupertinoIcons', const [
      'assets/fonts/CupertinoIcons.ttf',
    ]);
  });

  testWidgets('render phone golden', (WidgetTester tester) async {
    await _renderGolden(
      tester,
      size: const Size(390, 844),
      devicePixelRatio: 2.0,
      goldenPath: 'goldens/phone.png',
    );
  });

  testWidgets('render tablet golden', (WidgetTester tester) async {
    await _renderGolden(
      tester,
      size: const Size(1024, 768),
      devicePixelRatio: 2.0,
      goldenPath: 'goldens/tablet.png',
    );
  });

  testWidgets('run quantifiable ui and logic checks', (WidgetTester tester) async {
    final checkFile = File('assets/current_check.json');
    Map<String, dynamic>? checkSpec;
    if (checkFile.existsSync()) {
      checkSpec = jsonDecode(checkFile.readAsStringSync()) as Map<String, dynamic>;
    }

    tester.view.physicalSize = const Size(1024, 768) * 2.0;
    tester.view.devicePixelRatio = 2.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final interactionErrors = <String>[];
    final originalOnError = FlutterError.onError;
    FlutterError.onError = (FlutterErrorDetails details) {
      final singleLine = details
          .exceptionAsString()
          .replaceAll(RegExp(r'[\r\n]+'), ' ')
          .trim();
      interactionErrors.add(singleLine);
    };

    final initialResults = <Map<String, dynamic>>[];
    final probeResults = <Map<String, dynamic>>[];
    var uiMetrics = <String, dynamic>{};

    Future<void> pumpFresh() async {
      await tester.pumpWidget(const SizedBox.shrink());
      await tester.pump();
      // ignore: prefer_const_constructors
      await tester.pumpWidget(app.BenchApp());
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 400));
    }

    try {
      await pumpFresh();
      final initSnap = _collectSnapshot(tester);
      uiMetrics = {
        'textLength': initSnap.text.length,
        'controls': initSnap.controls,
        'graphics': initSnap.graphics,
      };

      if (checkSpec != null && checkSpec['initial_checks'] is List) {
        for (final raw in (checkSpec['initial_checks'] as List)) {
          if (raw is Map<String, dynamic>) {
            initialResults.add(_evalCheck(raw, initSnap));
          }
        }
      }

      if (checkSpec != null && checkSpec['logic_probes'] is List) {
        for (final raw in (checkSpec['logic_probes'] as List)) {
          if (raw is! Map<String, dynamic>) continue;
          final name = (raw['name'] ?? 'probe').toString();
          if (raw['reset'] == true) {
            await pumpFresh();
          }
          final before = _collectSnapshot(tester);
          final errBefore = interactionErrors.length;
          final actDetail = await _performFlutterAction(
            tester,
            (raw['action'] as Map<String, dynamic>?) ?? const {},
          );
          final after = _collectSnapshot(tester);
          final newErrs = interactionErrors.sublist(errBefore);

          if (actDetail == null) {
            probeResults.add({
              'name': name,
              'passed': false,
              'detail': 'action target not found',
            });
            continue;
          }
          final exp = _evalExpect(
            (raw['expect'] as Map<String, dynamic>?) ?? const {},
            before,
            after,
          );
          final errNote = newErrs.isNotEmpty ? ' (+${newErrs.length} runtime err)' : '';
          probeResults.add({
            'name': name,
            'passed': (exp['passed'] == true) && newErrs.isEmpty,
            'detail': '$actDetail -> ${exp['detail']}$errNote',
          });
        }
      }
    } finally {
      FlutterError.onError = originalOnError;
    }

    final payload = {
      'initial': initialResults,
      'probes': probeResults,
      'ui_metrics': uiMetrics,
      'interaction_errors': interactionErrors.take(20).toList(),
    };
    // ignore: avoid_print
    print('BENCH_CHECK_SUMMARY: ${jsonEncode(payload)}');
  });
}
