from dataclasses import replace
from time import time
from unittest.mock import Mock

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from app.jwt_verifier import JwtProof, TokenRejected


@pytest.fixture
def setup():
    key = Ed25519PrivateKey.generate()
    check = Mock(return_value=True)
    proof = JwtProof('https://issuer.invalid', 'nurpath-test', 'fixture-key',
                     key.public_key(), check)
    now = int(time())
    claims = dict(iss=proof.issuer, aud=proof.audience, sub='fixture-user',
                  iat=now, exp=now+300)
    return key, check, proof, claims


def sign(key, claims, **headers):
    return jwt.encode(claims, key, algorithm='EdDSA',
                      headers={'kid':'fixture-key', **headers})


def test_signature_and_session_required(setup):
    key, check, proof, claims = setup
    identity = proof.verify(sign(key, claims))
    assert (identity.issuer, identity.subject, identity.expires_at) == (
        claims['iss'], claims['sub'], claims['exp'])
    check.assert_called_once()


@pytest.mark.parametrize('change', [
    {'iss':'https://wrong.invalid'}, {'aud':'wrong'}, {'aud':['nurpath-test']},
    {'sub':''}, {'sub':' padded '}, {'iat':True}, {'exp':True},
])
def test_invalid_claims(setup, change):
    key, check, proof, claims = setup
    with pytest.raises(TokenRejected):
        proof.verify(sign(key, {**claims, **change}))
    check.assert_not_called()


@pytest.mark.parametrize('field', ['iss','aud','sub','iat','exp'])
def test_required_claims(setup, field):
    key, check, proof, claims = setup
    del claims[field]
    with pytest.raises(TokenRejected):
        proof.verify(sign(key, claims))
    check.assert_not_called()


@pytest.mark.parametrize('mode', ['expired','future','long','wrong-key','wrong-kid','remote-key','hmac','unsigned'])
def test_adversarial_tokens(setup, mode):
    key, check, proof, claims = setup
    if mode == 'expired':
        claims.update(iat=claims['iat']-300, exp=claims['iat']-1)
    elif mode == 'future':
        claims.update(iat=claims['iat']+100, exp=claims['exp']+100)
    elif mode == 'long':
        claims['exp'] = claims['iat']+901
    if mode == 'wrong-key':
        key = Ed25519PrivateKey.generate()
    if mode == 'hmac':
        token = jwt.encode(claims, 'x'*32, algorithm='HS256', headers={'kid':'fixture-key'})
    elif mode == 'unsigned':
        token = jwt.encode(claims, '', algorithm='none', headers={'kid':'fixture-key'})
    else:
        headers = {'kid':'wrong'} if mode == 'wrong-kid' else {'jku':'https://wrong.invalid'} if mode == 'remote-key' else {}
        token = sign(key, claims, **headers)
    with pytest.raises(TokenRejected):
        proof.verify(token)
    check.assert_not_called()


@pytest.mark.parametrize('status', [False, None, 1])
def test_session_must_explicitly_pass(setup, status):
    key, check, proof, claims = setup
    check.return_value = status
    with pytest.raises(TokenRejected):
        proof.verify(sign(key, claims))


def test_session_error_redacted(setup):
    key, check, proof, claims = setup
    check.side_effect = RuntimeError('fixture-secret')
    with pytest.raises(TokenRejected, match='^token rejected$'):
        proof.verify(sign(key, claims))


def test_invalid_key_configuration(setup):
    key, check, proof, claims = setup
    with pytest.raises(TokenRejected):
        replace(proof, public_key='wrong').verify(sign(key, claims))
    check.assert_not_called()
