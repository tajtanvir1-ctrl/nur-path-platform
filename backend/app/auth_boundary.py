"""Provider-neutral authentication boundary; no live verifier configured here.

Only server-selected adapters may create verified identities and principal records.
This module does not decode tokens or accept client-supplied roles or UUIDs.
"""
import re
from dataclasses import dataclass
from enum import Enum
from typing import Protocol
from uuid import UUID

_BEARER = re.compile(r'Bearer ([A-Za-z0-9._~+/\-]+=*)', re.ASCII | re.IGNORECASE)


class AuthRejected(Exception):
    """Generic authentication rejection; never include a token or provider error."""


class AccessDenied(Exception):
    """Generic authorization rejection."""


class Role(str, Enum):
    MEMBER = 'member'
    SCHOLAR = 'scholar'
    ADMIN = 'admin'


@dataclass(frozen=True)
class VerifiedIdentity:
    issuer: str
    subject: str
    expires_at: int


@dataclass(frozen=True)
class Principal:
    id: UUID
    active: bool
    roles: frozenset[Role]


class TokenVerifier(Protocol):
    def verify(self, token: str) -> VerifiedIdentity:
        """Verify signature, allowed algorithm, issuer, audience, lifetime and session status."""


class PrincipalResolver(Protocol):
    def resolve(self, issuer: str, subject: str) -> Principal | None:
        """Resolve verified provider identity to active server-owned principal and roles."""


def authenticate(header: str | None, *, verifier: TokenVerifier,
                 resolver: PrincipalResolver, now: int) -> Principal:
    """Fail closed on malformed headers, invalid adapter results or unavailable dependencies."""
    try:
        if not isinstance(header, str) or len(header) > 8192 or type(now) is not int:
            raise ValueError
        match = _BEARER.fullmatch(header)
        if match is None:
            raise ValueError
        identity = verifier.verify(match.group(1))
        if not isinstance(identity, VerifiedIdentity):
            raise ValueError
        if (not isinstance(identity.issuer, str) or not 0 < len(identity.issuer) <= 512
                or not identity.issuer.strip() or identity.issuer != identity.issuer.strip()
                or not isinstance(identity.subject, str) or not 0 < len(identity.subject) <= 255
                or not identity.subject.strip() or identity.subject != identity.subject.strip()
                or type(identity.expires_at) is not int or identity.expires_at <= now):
            raise ValueError
        principal = resolver.resolve(identity.issuer, identity.subject)
        if (not isinstance(principal, Principal) or principal.active is not True
                or not isinstance(principal.id, UUID) or principal.id.int == 0
                or not isinstance(principal.roles, frozenset) or not principal.roles
                or any(not isinstance(role, Role) for role in principal.roles)):
            raise ValueError
        return principal
    except Exception:
        raise AuthRejected('authentication rejected') from None


def require_role(principal: Principal, role: Role) -> None:
    if (not isinstance(principal, Principal) or principal.active is not True
            or not isinstance(role, Role) or not isinstance(principal.roles, frozenset)
            or any(not isinstance(item, Role) for item in principal.roles)
            or role not in principal.roles):
        raise AccessDenied('access denied')


def require_owner(principal: Principal, owner_id: UUID) -> None:
    # Admin and scholar status never implicitly bypass private object ownership.
    if (not isinstance(principal, Principal) or principal.active is not True
            or not isinstance(principal.id, UUID) or principal.id.int == 0
            or not isinstance(owner_id, UUID) or principal.id != owner_id):
        raise AccessDenied('access denied')
