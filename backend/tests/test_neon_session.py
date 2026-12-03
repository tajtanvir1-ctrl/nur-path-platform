from datetime import datetime, timedelta, timezone

import httpx
import pytest

from app.auth_boundary import AuthRejected
from app.neon_session import NeonSessionVerifier

BASE = 'https://ep-fixture.neonauth.c-15.us-east-1.aws.neon.tech/neondb/auth'
TOKEN = 'fixture-session-token'


def session():
    return {'user': {'id': 'fixture-user', 'emailVerified': True, 'role': 'admin'},
            'session': {'id': 'fixture-session', 'userId': 'fixture-user',
                        'expiresAt': (datetime.now(timezone.utc)+timedelta(minutes=10)).isoformat()}}


def verifier(handler):
    return NeonSessionVerifier(BASE, expected_base_url=BASE,
                               transport=httpx.MockTransport(handler))


def test_provider_checks_fresh_session_and_ignores_provider_role():
    calls = []
    def handle(request):
        calls.append(request)
        assert request.url.path == '/neondb/auth/get-session'
        assert request.url.params['disableCookieCache'] == 'true'
        assert request.headers['authorization'] == 'Bearer ' + TOKEN
        assert 'cookie' not in request.headers
        return httpx.Response(200,json=session(),headers={'Set-Cookie':'fixture=never-reuse'})
    v = verifier(handle)
    for _ in range(2):
        identity = v.verify(TOKEN)
        assert identity.issuer == BASE and identity.subject == 'fixture-user'
        assert not hasattr(identity,'role')
    assert len(calls) == 2


@pytest.mark.parametrize('bad', [None, {}, {'user':None,'session':None}])
def test_no_valid_session_rejected(bad):
    with pytest.raises(AuthRejected):
        verifier(lambda _: httpx.Response(200,json=bad)).verify(TOKEN)


@pytest.mark.parametrize('mode', ['unverified','banned','mismatch','expired','naive','missing-id'])
def test_invalid_provider_identity(mode):
    data = session()
    if mode == 'unverified':
        data['user']['emailVerified'] = False
    elif mode == 'banned':
        data['user']['banned'] = True
    elif mode == 'mismatch':
        data['session']['userId'] = 'other-user'
    elif mode == 'expired':
        data['session']['expiresAt'] = (datetime.now(timezone.utc)-timedelta(seconds=5)).isoformat()
    elif mode == 'naive':
        data['session']['expiresAt'] = '2099-01-01T00:00:00'
    else:
        del data['session']['id']
    with pytest.raises(AuthRejected):
        verifier(lambda _: httpx.Response(200,json=data)).verify(TOKEN)


@pytest.mark.parametrize('status',[302,401,403,429,500])
def test_http_failure_never_redirects(status):
    calls = []
    def handle(request):
        calls.append(request)
        return httpx.Response(status,headers={'location':'https://untrusted.invalid/'})
    with pytest.raises(AuthRejected,match='^authentication rejected$'):
        verifier(handle).verify(TOKEN)
    assert len(calls) == 1


@pytest.mark.parametrize('mode',['large','invalid-json','compressed','timeout'])
def test_untrusted_response_rejected(mode):
    def handle(request):
        if mode == 'timeout':
            raise httpx.ReadTimeout('fixture-secret',request=request)
        if mode == 'large':
            return httpx.Response(200,content=b'x'*65537,headers={'content-type':'application/json'})
        if mode == 'compressed':
            return httpx.Response(200,json=session(),headers={'content-encoding':'identity, gzip'})
        return httpx.Response(200,content=b'bad',headers={'content-type':'application/json'})
    with pytest.raises(AuthRejected,match='^authentication rejected$'):
        verifier(handle).verify(TOKEN)


@pytest.mark.parametrize('url',[BASE+'/','http://'+BASE[8:],BASE+'?x=1',
                               BASE+'#fragment','https://evil.invalid/neondb/auth'])
def test_wrong_provider_rejected(url):
    with pytest.raises(ValueError):
        NeonSessionVerifier(url,expected_base_url=url)


def test_different_expected_endpoint_rejected():
    with pytest.raises(ValueError):
        NeonSessionVerifier(BASE,expected_base_url=BASE.replace('fixture','other'))


@pytest.mark.parametrize('token',['','a b','x\r\ny','a'*8186])
def test_invalid_token_not_sent(token):
    def handle(_):
        pytest.fail('network attempted')
    with pytest.raises(AuthRejected):
        verifier(handle).verify(token)
