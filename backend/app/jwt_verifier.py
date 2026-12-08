"""Offline asymmetric JWT proof boundary; not a live provider adapter."""
from dataclasses import dataclass
from typing import Callable

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


class TokenRejected(Exception):
    pass


@dataclass(frozen=True)
class SignedIdentity:
    issuer: str
    subject: str
    expires_at: int


@dataclass(frozen=True)
class JwtProof:
    issuer: str
    audience: str
    key_id: str
    public_key: Ed25519PublicKey
    # Must be a server-owned provider-specific purpose/session validator.
    session_check: Callable[[dict], bool]
    max_lifetime_seconds: int = 900

    def verify(self, token: str) -> SignedIdentity:
        try:
            if (not isinstance(token, str) or len(token) > 8192
                    or not isinstance(self.public_key, Ed25519PublicKey)
                    or not self.issuer or not self.audience or not self.key_id
                    or type(self.max_lifetime_seconds) is not int
                    or not 0 < self.max_lifetime_seconds <= 900):
                raise ValueError
            header = jwt.get_unverified_header(token)
            if (header.get('alg') != 'EdDSA' or header.get('kid') != self.key_id
                    or set(header) - {'alg', 'kid', 'typ'}):
                raise ValueError
            claims = jwt.decode(token, self.public_key, algorithms=['EdDSA'],
                                issuer=self.issuer, audience=self.audience,
                                options={'require': ['iss', 'aud', 'sub', 'iat', 'exp'],
                                         'strict_aud': True})
            if (type(claims['iat']) is not int or type(claims['exp']) is not int
                    or not 0 < claims['exp'] - claims['iat'] <= self.max_lifetime_seconds
                    or not isinstance(claims['sub'], str)
                    or not 0 < len(claims['sub']) <= 255
                    or not claims['sub'].strip() or claims['sub'] != claims['sub'].strip()
                    or claims['iss'] != self.issuer or claims['aud'] != self.audience
                    or self.session_check(claims.copy()) is not True):
                raise ValueError
            return SignedIdentity(claims['iss'], claims['sub'], claims['exp'])
        except Exception:
            raise TokenRejected('token rejected') from None
