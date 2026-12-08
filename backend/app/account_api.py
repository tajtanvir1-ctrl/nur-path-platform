"""Current-account HTTP boundary. Real provider and database adapters must be supplied server-side."""
from dataclasses import dataclass
from time import time
from typing import Callable, Literal
from uuid import UUID

from fastapi import APIRouter, Request, Response, Security
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from app.auth_boundary import AuthRejected, Principal, PrincipalResolver, Role, TokenVerifier, authenticate

router = APIRouter()
bearer = HTTPBearer(auto_error=False)


class AccountView(BaseModel):
    id: UUID
    roles: list[Role]
    locale: Literal['bn', 'en', 'ar', 'ur']


class AccountError(BaseModel):
    detail: str


@dataclass(frozen=True)
class AccountService:
    verifier: TokenVerifier
    resolver: PrincipalResolver
    read_locale: Callable[[Principal], str | None]

    def current(self, header: str | None) -> AccountView:
        actor = authenticate(header, verifier=self.verifier, resolver=self.resolver, now=int(time()))
        locale = self.read_locale(actor)
        if locale not in ('bn', 'en', 'ar', 'ur'):
            raise RuntimeError('account unavailable')
        return AccountView(id=actor.id, roles=sorted(actor.roles, key=lambda role: role.value), locale=locale)


@router.get('/api/v1/account/me', response_model=AccountView,
            responses={401: {'model': AccountError, 'description': 'Authentication rejected'},
                       503: {'model': AccountError, 'description': 'Account unavailable'}})
def current_account(request: Request, response: Response, _credentials=Security(bearer)):
    no_store = {'Cache-Control': 'no-store'}
    service = getattr(request.app.state, 'account_service', None)
    if not isinstance(service, AccountService):
        return JSONResponse(status_code=503, content={'detail': 'account unavailable'}, headers=no_store)
    headers = request.headers.getlist('authorization')
    try:
        account = service.current(headers[0] if len(headers) == 1 else None)
    except AuthRejected:
        return JSONResponse(status_code=401, content={'detail': 'authentication rejected'},
                            headers={**no_store, 'WWW-Authenticate': 'Bearer'})
    except Exception:
        return JSONResponse(status_code=503, content={'detail': 'account unavailable'}, headers=no_store)
    response.headers.update(no_store)
    return account
