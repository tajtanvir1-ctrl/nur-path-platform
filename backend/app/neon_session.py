"""Candidate opaque-session verifier; no automatic live service activation.

Trust only the separately configured managed Auth HTTPS endpoint. This is not
a JWT verifier; the provider must validate the opaque session on each request.
"""
import json
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

import httpx

from app.auth_boundary import AuthRejected, VerifiedIdentity

_TOKEN = re.compile(r'[A-Za-z0-9._~+/\-]+=*', re.ASCII)
_HOST = re.compile(r'ep-[a-z0-9-]+\.neonauth\.[a-z0-9.-]+\.neon\.tech\Z', re.ASCII)
_PATH = re.compile(r'/[A-Za-z0-9_-]+/auth\Z', re.ASCII)
_MAX_RESPONSE = 65536


class NeonSessionVerifier:
    def __init__(self, base_url: str, *, expected_base_url: str, transport=None):
        try:
            parsed = urlsplit(base_url)
            if (base_url != expected_base_url or parsed.scheme != 'https'
                    or parsed.netloc != parsed.hostname or not _HOST.fullmatch(parsed.hostname or '')
                    or not _PATH.fullmatch(parsed.path) or parsed.query or parsed.fragment
                    or any(c.isspace() for c in base_url)):
                raise ValueError
        except Exception:
            raise ValueError('auth provider configuration rejected') from None
        self._base_url = base_url
        self._transport = transport

    def verify(self, token: str) -> VerifiedIdentity:
        try:
            if not isinstance(token, str) or len(token) > 8185 or not _TOKEN.fullmatch(token):
                raise ValueError
            # A fresh client never reuses cookies across users. No redirects,
            # environment proxies, cached session proof, or unbounded responses.
            with httpx.Client(timeout=httpx.Timeout(5.0), follow_redirects=False,
                              trust_env=False, transport=self._transport) as client:
                with client.stream(
                    'GET', self._base_url + '/get-session',
                    params={'disableCookieCache': 'true'},
                    headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json',
                             'Cache-Control': 'no-store', 'Accept-Encoding': 'identity'},
                ) as response:
                    if response.status_code != 200 or response.headers.get('content-type','').split(';')[0].strip().lower() != 'application/json':
                        raise ValueError
                    if response.headers.get('content-encoding', 'identity').lower() != 'identity':
                        raise ValueError
                    body = bytearray()
                    for chunk in response.iter_bytes(chunk_size=4096):
                        body.extend(chunk)
                        if len(body) > _MAX_RESPONSE:
                            raise ValueError
                    data = json.loads(body)
            if not isinstance(data, dict):
                raise ValueError
            user, session = data['user'], data['session']
            subject = user['id']
            if (not isinstance(subject, str) or not 0 < len(subject) <= 255
                    or not subject.strip() or subject != subject.strip()
                    or user.get('emailVerified') is not True
                    or user.get('banned', False) is not False
                    or session['userId'] != subject
                    or not isinstance(session.get('id'), str) or not session['id']):
                raise ValueError
            expiry = datetime.fromisoformat(session['expiresAt'])
            if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
                raise ValueError
            return VerifiedIdentity(self._base_url, subject, int(expiry.timestamp()))
        except Exception:
            raise AuthRejected('authentication rejected') from None
