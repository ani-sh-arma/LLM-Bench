import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' show Size;

import 'package:flutter/foundation.dart';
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
}
