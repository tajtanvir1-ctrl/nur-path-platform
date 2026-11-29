from dataclasses import replace
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.auth_boundary import (
    AccessDenied, AuthRejected, Principal, Role, VerifiedIdentity,
    authenticate, require_owner, require_role,
)

NOW = 1000
IDENTITY = VerifiedIdentity('https://issuer.invalid', 'fixture-subject', NOW + 60)
ACTOR = Principal(UUID(int=1), True, frozenset({Role.MEMBER}))


def adapters():
    verifier = Mock()
    resolver = Mock()
    verifier.verify.return_value = IDENTITY
    resolver.resolve.return_value = ACTOR
    return verifier, resolver


def run(verifier, resolver, header='Bearer fixture-token'):
    return authenticate(header, verifier=verifier, resolver=resolver, now=NOW)


def test_verified_identity_resolves_server_owned_principal():
    verifier, resolver = adapters()
    assert run(verifier, resolver) == ACTOR
    verifier.verify.assert_called_once_with('fixture-token')
    resolver.resolve.assert_called_once_with(IDENTITY.issuer, IDENTITY.subject)


@pytest.mark.parametrize('header', [None, '', 'Basic abc', 'Bearer ', 'Bearer a b',
    'Bearer abc, Bearer def', 'Bearer abc\n', 'Bearer ' + 'a' * 8192])
def test_malformed_header_never_reaches_verifier(header):
    verifier, resolver = adapters()
    with pytest.raises(AuthRejected, match='authentication rejected'):
        run(verifier, resolver, header)
    verifier.verify.assert_not_called()
    resolver.resolve.assert_not_called()


@pytest.mark.parametrize('identity', [
    None, replace(IDENTITY, expires_at=NOW), replace(IDENTITY, expires_at=NOW-1),
    replace(IDENTITY, expires_at=True), replace(IDENTITY, issuer=' '),
    replace(IDENTITY, issuer='x'*513), replace(IDENTITY, subject=''),
    replace(IDENTITY, subject='x'*256),
])
def test_invalid_verified_identity_never_reaches_mapping(identity):
    verifier, resolver = adapters()
    verifier.verify.return_value = identity
    with pytest.raises(AuthRejected):
        run(verifier, resolver)
    resolver.resolve.assert_not_called()


@pytest.mark.parametrize('principal', [
    None, replace(ACTOR, active=False), replace(ACTOR, id=UUID(int=0)),
    replace(ACTOR, roles=frozenset()), replace(ACTOR, roles=frozenset({'admin'})),
])
def test_unmapped_disabled_or_malformed_principal_denied(principal):
    verifier, resolver = adapters()
    resolver.resolve.return_value = principal
    with pytest.raises(AuthRejected):
        run(verifier, resolver)


@pytest.mark.parametrize('dependency', ['verifier', 'resolver'])
def test_dependency_error_redacted(dependency):
    verifier, resolver = adapters()
    target = verifier.verify if dependency == 'verifier' else resolver.resolve
    target.side_effect = RuntimeError('fixture-secret')
    with pytest.raises(AuthRejected) as exc:
        run(verifier, resolver)
    assert str(exc.value) == 'authentication rejected'


def test_member_role_required():
    require_role(ACTOR, Role.MEMBER)
    with pytest.raises(AccessDenied):
        require_role(ACTOR, Role.ADMIN)


@pytest.mark.parametrize('role', list(Role))
def test_owner_isolation_even_for_privileged_roles(role):
    principal = replace(ACTOR, roles=frozenset({role}))
    require_owner(principal, ACTOR.id)
    with pytest.raises(AccessDenied):
        require_owner(principal, UUID(int=2))


def test_disabled_actor_denied_both_checks():
    disabled = replace(ACTOR, active=False)
    with pytest.raises(AccessDenied):
        require_role(disabled, Role.MEMBER)
    with pytest.raises(AccessDenied):
        require_owner(disabled, ACTOR.id)
