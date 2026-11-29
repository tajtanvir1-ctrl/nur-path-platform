import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nur_path/main.dart';

void main() {
  testWidgets('foundation shows five destinations and navigates', (tester) async {
    await tester.pumpWidget(const NurPathApp(locale: Locale('en')));
    await tester.pumpAndSettle();
    expect(find.byType(NavigationDestination), findsNWidgets(5));
    expect(find.byKey(const ValueKey('foundation-tab-home')), findsOneWidget);
    for (final entry in {
      'Quran': 'quran', 'Worship': 'worship', 'Nur AI': 'nur-ai', 'More': 'more',
      'Home': 'home',
    }.entries) {
      await tester.tap(find.widgetWithText(NavigationDestination, entry.key));
      await tester.pumpAndSettle();
      expect(find.byKey(ValueKey('foundation-tab-${entry.value}')), findsOneWidget);
    }
  });

  for (final entry in {
    'bn': TextDirection.ltr, 'en': TextDirection.ltr,
    'ar': TextDirection.rtl, 'ur': TextDirection.rtl,
  }.entries) {
    testWidgets('${entry.key} shell resolves direction', (tester) async {
      await tester.pumpWidget(NurPathApp(locale: Locale(entry.key)));
      await tester.pumpAndSettle();
      final home = tester.element(find.byKey(const ValueKey('foundation-tab-home')));
      expect(Directionality.of(home), entry.value);
      expect(find.byType(NavigationDestination), findsNWidgets(5));
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('wide shell uses rail and preserves selection on resize', (tester) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(1000, 700);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(const NurPathApp(locale: Locale('en')));
    await tester.pumpAndSettle();
    expect(find.byType(NavigationRail), findsOneWidget);
    expect(find.byType(NavigationBar), findsNothing);
    await tester.tap(find.text('Quran'));
    await tester.pumpAndSettle();
    expect(find.byKey(const ValueKey('foundation-tab-quran')), findsOneWidget);
    tester.view.physicalSize = const Size(390, 844);
    await tester.pumpAndSettle();
    expect(find.byType(NavigationBar), findsOneWidget);
    expect(find.byKey(const ValueKey('foundation-tab-quran')), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('dark theme is applied and preview remains explicit', (tester) async {
    await tester.pumpWidget(const NurPathApp(locale: Locale('en'), themeMode: ThemeMode.dark));
    await tester.pumpAndSettle();
    final home = tester.element(find.byKey(const ValueKey('foundation-tab-home')));
    expect(Theme.of(home).brightness, Brightness.dark);
    expect(find.text('Development preview — features are not enabled yet.'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
