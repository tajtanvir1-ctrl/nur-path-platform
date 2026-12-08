import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nur_path/main.dart';
import 'package:nur_path/development_account.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

void main() {
  for (final language in NurPathApp.supportedLocales) {
    testWidgets('development credentials form ${language.languageCode}', (tester) async {
      await tester.pumpWidget(MaterialApp(
        locale: language,
        localizationsDelegates: GlobalMaterialLocalizations.delegates,
        supportedLocales: NurPathApp.supportedLocales,
        home: Scaffold(body: DevelopmentAccount(apiOrigin: Uri.https('fixture.invalid'))),
      ));
      await tester.pumpAndSettle();
      final fields = tester.widgetList<TextField>(find.byType(TextField)).toList();
      expect(fields, hasLength(2));
      expect(fields.last.obscureText, isTrue);
      expect(Directionality.of(tester.element(find.byType(DevelopmentAccount))),
          ['ar', 'ur'].contains(language.languageCode) ? TextDirection.rtl : TextDirection.ltr);
    });
  }

  testWidgets('logout failure clears local session and reports uncertainty', (tester) async {
    final calls = <String>[];
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: DevelopmentAccount(
      apiOrigin: Uri.https('fixture.invalid'),
      requestOverride: (uri, {body, bearer}) async {
        calls.add(uri.path);
        if (uri.path.endsWith('/sign-in/email')) return {'token': 'fixture-token'};
        expect(bearer, 'fixture-token');
        if (uri.path.endsWith('/sign-out')) throw StateError('fixture failure');
        return {'id': 'fixture-account', 'roles': ['member']};
      },
    ))));
    await tester.tap(find.text('Sign in'));
    await tester.pumpAndSettle();
    expect(find.text('Account verified'), findsOneWidget);
    await tester.tap(find.text('Sign out'));
    await tester.pumpAndSettle();
    expect(find.text('Signed out locally. Server sign-out was not confirmed.'), findsOneWidget);
    expect(find.text('Sign in'), findsOneWidget);
    expect(find.text('Check session'), findsNothing);
    expect(find.text('Account verified'), findsNothing);
    expect(calls, ['/neondb/auth/sign-in/email', '/api/v1/account/me', '/neondb/auth/sign-out']);
  });

  testWidgets('malformed session token never reaches account endpoint', (tester) async {
    var calls = 0;
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: DevelopmentAccount(
      apiOrigin: Uri.https('fixture.invalid'),
      requestOverride: (uri, {body, bearer}) async {
        calls++;
        return {'token': 'invalid token'};
      },
    ))));
    await tester.tap(find.text('Sign in'));
    await tester.pumpAndSettle();
    expect(calls, 1);
    expect(find.text('Request failed. Please retry.'), findsOneWidget);
    expect(find.text('Check session'), findsNothing);
  });

  testWidgets('disposed sign-in cannot restore session or query account', (tester) async {
    final pending = Completer<Map<String, dynamic>>();
    var calls = 0;
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: DevelopmentAccount(
      apiOrigin: Uri.https('fixture.invalid'),
      requestOverride: (uri, {body, bearer}) {
        calls++;
        return pending.future;
      },
    ))));
    await tester.tap(find.text('Sign in'));
    await tester.pump();
    expect(calls, 1);
    await tester.pumpWidget(const SizedBox.shrink());
    pending.complete({'token': 'fixture-token'});
    await tester.pumpAndSettle();
    expect(calls, 1);
    expect(tester.takeException(), isNull);
  });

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

  testWidgets('narrow Urdu shell keeps all destinations and selected label', (tester) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(320, 640);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(const NurPathApp(locale: Locale('ur')));
    await tester.pumpAndSettle();
    final bar = tester.widget<NavigationBar>(find.byType(NavigationBar));
    expect(bar.destinations.length, 5);
    expect(bar.labelBehavior, NavigationDestinationLabelBehavior.onlyShowSelected);
    final home = tester.element(find.byKey(const ValueKey('foundation-tab-home')));
    expect(Directionality.of(home), TextDirection.rtl);
    expect(tester.takeException(), isNull);
  });

  testWidgets('large text selects compact navigation without losing destinations', (tester) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(1000, 700);
    tester.platformDispatcher.textScaleFactorTestValue = 2.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    await tester.pumpWidget(const NurPathApp(locale: Locale('en')));
    await tester.pumpAndSettle();
    expect(find.byType(NavigationRail), findsNothing);
    final bar = tester.widget<NavigationBar>(find.byType(NavigationBar));
    expect(bar.destinations.length, 5);
    expect(bar.labelBehavior, NavigationDestinationLabelBehavior.onlyShowSelected);
    expect(tester.takeException(), isNull);
  });

  test('foreground and background token pairs meet 4.5 contrast ratio', () {
    double contrast(Color a, Color b) {
      final x = a.computeLuminance();
      final y = b.computeLuminance();
      return ((x > y ? x : y) + 0.05) / ((x < y ? x : y) + 0.05);
    }
    for (final brightness in Brightness.values) {
      final scheme = NurPathTokens.theme(brightness).colorScheme;
      for (final pair in [
        [scheme.primary, scheme.onPrimary],
        [scheme.secondary, scheme.onSecondary],
        [scheme.surface, scheme.onSurface],
        [scheme.secondaryContainer, scheme.onSecondaryContainer],
      ]) {
        expect(contrast(pair[0], pair[1]), greaterThanOrEqualTo(4.5));
      }
    }
  });
}
