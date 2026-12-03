import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';

/// In-memory session, bound to one development provider and a build-time API origin.
class DevelopmentAccount extends StatefulWidget {
  const DevelopmentAccount({super.key, required this.apiOrigin});
  final Uri apiOrigin;

  @override
  State<DevelopmentAccount> createState() => _DevelopmentAccountState();
}

class _DevelopmentAccountState extends State<DevelopmentAccount> {
  static final auth = Uri.https(
    'ep-blue-hat-bbcq2heq.neonauth.c-15.us-east-1.aws.neon.tech',
    '/neondb/auth/',
  );
  final email = TextEditingController();
  final password = TextEditingController();
  String? token;
  bool verified = false;
  bool busy = false;
  bool error = false;
  static const labels = {
    'en': [
      'Email',
      'Password',
      'Sign in',
      'Account verified',
      'Check session',
      'Sign out',
      'Request failed. Please retry.',
    ],
    'bn': [
      'ইমেইল',
      'পাসওয়ার্ড',
      'প্রবেশ করুন',
      'অ্যাকাউন্ট যাচাই হয়েছে',
      'সেশন যাচাই করুন',
      'সাইন আউট',
      'অনুরোধ ব্যর্থ হয়েছে। আবার চেষ্টা করুন।',
    ],
    'ar': [
      'البريد الإلكتروني',
      'كلمة المرور',
      'تسجيل الدخول',
      'تم التحقق من الحساب',
      'تحقق من الجلسة',
      'تسجيل الخروج',
      'تعذر إكمال الطلب. أعد المحاولة.',
    ],
    'ur': [
      'ای میل',
      'پاس ورڈ',
      'سائن ان',
      'اکاؤنٹ کی تصدیق ہو گئی',
      'سیشن چیک کریں',
      'سائن آؤٹ',
      'درخواست ناکام ہوئی۔ دوبارہ کوشش کریں۔',
    ],
  };

  Future<Map<String, dynamic>> request(
    Uri uri, {
    Map<String, String>? body,
    String? bearer,
  }) async {
    final client = HttpClient()..connectionTimeout = const Duration(seconds: 8);
    try {
      return await (() async {
        final req = await client.openUrl(body == null ? 'GET' : 'POST', uri);
        req.followRedirects = false;
        req.headers.set(HttpHeaders.acceptHeader, 'application/json');
        if (bearer != null)
          req.headers.set(HttpHeaders.authorizationHeader, 'Bearer $bearer');
        if (body != null) {
          req.headers.contentType = ContentType.json;
          req.write(jsonEncode(body));
        }
        final res = await req.close();
        if (res.statusCode == 401 && bearer != null) token = null;
        if (res.statusCode != 200) throw const FormatException();
        final buffer = <int>[];
        await for (final chunk in res) {
          if (buffer.length + chunk.length > 65536)
            throw const FormatException();
          buffer.addAll(chunk);
        }
        return jsonDecode(utf8.decode(buffer)) as Map<String, dynamic>;
      })().timeout(const Duration(seconds: 15));
    } finally {
      client.close(force: true);
    }
  }

  Future<void> run({bool logout = false}) async {
    if (busy) return;
    setState(() {
      busy = true;
      error = false;
      verified = false;
    });
    try {
      if (logout) {
        final result = await request(
          auth.resolve('sign-out'),
          body: {},
          bearer: token,
        );
        if (result['success'] != true) throw const FormatException();
        token = null;
      } else {
        if (token == null) {
          final credentials = {
            'email': email.text.trim(),
            'password': password.text,
          };
          password.clear();
          final result = await request(
            auth.resolve('sign-in/email'),
            body: credentials,
          );
          final value = result['token'];
          if (value is! String || value.isEmpty || value.length > 8185)
            throw const FormatException();
          token = value;
        }
        final account = await request(
          widget.apiOrigin.resolve('/api/v1/account/me'),
          bearer: token,
        );
        verified = account['id'] is String && account['roles'] is List;
        if (!verified) throw const FormatException();
      }
    } catch (_) {
      error = true;
    } finally {
      if (mounted)
        setState(() {
          busy = false;
        });
    }
  }

  @override
  void dispose() {
    email.dispose();
    password.dispose();
    token = null;
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final copy =
        labels[Localizations.localeOf(context).languageCode] ?? labels['en']!;
    return ListView(
      padding: const EdgeInsets.all(24),
      children: [
        if (token == null) ...[
          TextField(
            controller: email,
            enabled: !busy,
            keyboardType: TextInputType.emailAddress,
            decoration: InputDecoration(labelText: copy[0]),
          ),
          TextField(
            controller: password,
            enabled: !busy,
            obscureText: true,
            enableSuggestions: false,
            autocorrect: false,
            decoration: InputDecoration(labelText: copy[1]),
          ),
        ],
        if (verified) Text(copy[3]),
        if (error) Text(copy[6]),
        FilledButton(
          onPressed: busy ? null : () => run(),
          child: Text(token == null ? copy[2] : copy[4]),
        ),
        if (token != null)
          TextButton(
            onPressed: busy ? null : () => run(logout: true),
            child: Text(copy[5]),
          ),
      ],
    );
  }
}
