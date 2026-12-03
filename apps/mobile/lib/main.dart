import 'package:flutter/material.dart';
import 'development_account.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

void main() => runApp(const NurPathApp());

/// Shared foundation tokens; gold is decorative, not a small-text color.
abstract final class NurPathTokens {
  static const emerald = Color(0xFF123D32);
  static const forest = Color(0xFF397A62);
  static const gold = Color(0xFFB89A5B);
  static const ivory = Color(0xFFF7F5ED);
  static const sage = Color(0xFFDEE4D8);
  static const ink = Color(0xFF182820);
  static const gap = 16.0;
  static const sectionGap = 24.0;
  static const radius = 24.0;
  static const railBreakpoint = 840.0;

  static ThemeData theme(Brightness brightness) {
    final dark = brightness == Brightness.dark;
    final seed = ColorScheme.fromSeed(seedColor: emerald, brightness: brightness);
    final scheme = dark ? seed : seed.copyWith(
      primary: emerald, onPrimary: ivory, secondary: forest,
      onSecondary: Colors.white, surface: ivory, onSurface: ink,
      secondaryContainer: sage, onSecondaryContainer: ink,
    );
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: scheme.surface,
      appBarTheme: AppBarTheme(
        backgroundColor: scheme.surface, foregroundColor: scheme.onSurface,
        centerTitle: false,
      ),
      navigationBarTheme: NavigationBarThemeData(
        height: 76, indicatorColor: scheme.secondaryContainer,
      ),
      navigationRailTheme: NavigationRailThemeData(
        indicatorColor: scheme.secondaryContainer, useIndicator: true,
      ),
    );
  }
}

/// Development foundation; domain screens remain explicitly unavailable.
class NurPathApp extends StatelessWidget {
  const NurPathApp({super.key, this.locale, this.themeMode = ThemeMode.system});

  final Locale? locale;
  final ThemeMode themeMode;
  static const supportedLocales = [
    Locale('bn'), Locale('en'), Locale('ar'), Locale('ur'),
  ];

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Nur Path',
      locale: locale,
      supportedLocales: supportedLocales,
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      theme: NurPathTokens.theme(Brightness.light),
      darkTheme: NurPathTokens.theme(Brightness.dark),
      themeMode: themeMode,
      home: const _FoundationShell(),
    );
  }
}

class _FoundationShell extends StatefulWidget {
  const _FoundationShell();

  @override
  State<_FoundationShell> createState() => _FoundationShellState();
}

class _FoundationShellState extends State<_FoundationShell> {
  int _selected = 0;

  static const _ids = ['home', 'quran', 'worship', 'nur-ai', 'more'];
  static const _icons = [
    Icons.home_outlined, Icons.menu_book_outlined, Icons.nightlight_outlined,
    Icons.auto_awesome_outlined, Icons.grid_view_outlined,
  ];
  static const _labels = <String, List<String>>{
    'bn': ['হোম', 'কুরআন', 'ইবাদত', 'নূর AI', 'আরও'],
    'en': ['Home', 'Quran', 'Worship', 'Nur AI', 'More'],
    'ar': ['الرئيسية', 'القرآن', 'العبادة', 'نور AI', 'المزيد'],
    'ur': ['ہوم', 'قرآن', 'عبادت', 'نور AI', 'مزید'],
  };
  static const _brand = <String, String>{
    'bn': 'নূর পথ', 'en': 'Nur Path', 'ar': 'نور الطريق', 'ur': 'نور پاتھ',
  };
  static const _preview = <String, String>{
    'bn': 'ডেভেলপমেন্ট প্রিভিউ — ফিচার এখনও চালু হয়নি।',
    'en': 'Development preview — features are not enabled yet.',
    'ar': 'معاينة التطوير — الميزات غير مفعلة بعد.',
    'ur': 'ڈیولپمنٹ پیش نظارہ — فیچرز ابھی فعال نہیں ہیں۔',
  };

  void _select(int index) => setState(() => _selected = index);

  @override
  Widget build(BuildContext context) {
    final language = Localizations.localeOf(context).languageCode;
    final labels = _labels[language] ?? _labels['en']!;
    final size = MediaQuery.sizeOf(context);
    final largeText = MediaQuery.textScalerOf(context).scale(1) >= 1.5;
    final rail = size.width >= NurPathTokens.railBreakpoint &&
        size.height >= 600 && !largeText;
    const origin = String.fromEnvironment('NP_DEV_ACCOUNT_API_ORIGIN');
    final api = Uri.tryParse(origin);
    final enableAccount = api != null && api.scheme == 'https' && api.host.isNotEmpty &&
        api.userInfo.isEmpty && !api.hasQuery && !api.hasFragment && (api.path == '' || api.path == '/');
    final preview = _PreviewPanel(
      title: labels[_selected], message: _preview[language] ?? _preview['en']!,
      icon: _icons[_selected], destinationId: _ids[_selected],
    );
    final content = enableAccount ? IndexedStack(index: _selected == 4 ? 1 : 0,
        children: [preview, DevelopmentAccount(apiOrigin: api)]) : preview;
    return Scaffold(
      appBar: AppBar(title: Text(_brand[language] ?? _brand['en']!)),
      body: SafeArea(
        child: rail ? Row(
          children: [
            NavigationRail(
              selectedIndex: _selected,
              onDestinationSelected: _select,
              labelType: NavigationRailLabelType.all,
              destinations: List.generate(_ids.length, (index) =>
                NavigationRailDestination(icon: Icon(_icons[index]), label: Text(labels[index]))),
            ),
            const VerticalDivider(width: 1),
            Expanded(child: content),
          ],
        ) : content,
      ),
      bottomNavigationBar: rail ? null : NavigationBar(
        selectedIndex: _selected,
        onDestinationSelected: _select,
        labelBehavior: size.width < 360 || largeText
            ? NavigationDestinationLabelBehavior.onlyShowSelected
            : NavigationDestinationLabelBehavior.alwaysShow,
        destinations: List.generate(_ids.length, (index) => NavigationDestination(
          icon: Icon(_icons[index]), label: labels[index],
        )),
      ),
    );
  }
}

class _PreviewPanel extends StatelessWidget {
  const _PreviewPanel({
    required this.title, required this.message,
    required this.icon, required this.destinationId,
  });

  final String title;
  final String message;
  final IconData icon;
  final String destinationId;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(NurPathTokens.sectionGap),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480),
          child: Card(
            margin: EdgeInsets.zero,
            elevation: 0,
            color: colors.secondaryContainer,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(NurPathTokens.radius),
            ),
            child: Padding(
              padding: const EdgeInsets.all(NurPathTokens.sectionGap),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  ExcludeSemantics(child: Icon(icon, size: 48, color: colors.onSecondaryContainer)),
                  const SizedBox(height: NurPathTokens.gap),
                  Semantics(
                    header: true,
                    child: Text(title,
                      key: ValueKey('foundation-tab-$destinationId'),
                      style: theme.textTheme.headlineMedium?.copyWith(
                        color: colors.onSecondaryContainer,
                      ), textAlign: TextAlign.center),
                  ),
                  const SizedBox(height: NurPathTokens.gap),
                  const ExcludeSemantics(child: SizedBox(
                    width: 32, height: 3, child: ColoredBox(color: NurPathTokens.gold),
                  )),
                  const SizedBox(height: NurPathTokens.gap),
                  Text(message, style: theme.textTheme.bodyLarge?.copyWith(
                    color: colors.onSecondaryContainer,
                  ), textAlign: TextAlign.center),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
