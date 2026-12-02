import os
from typing import Literal

from fastapi import APIRouter, FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.readiness import database_ready
from app.account_api import router as account_router

health = APIRouter()


class LiveStatus(BaseModel):
    status: Literal['alive'] = 'alive'


class ReadyStatus(BaseModel):
    status: Literal['ready'] = 'ready'


class NotReadyStatus(BaseModel):
    status: Literal['not_ready'] = 'not_ready'


@health.get('/api/v1/health/live', response_model=LiveStatus)
def live() -> LiveStatus:
    return LiveStatus()


@health.get('/api/v1/health/ready', response_model=ReadyStatus,
         responses={503: {'model': NotReadyStatus, 'description': 'Database not ready'}})
def ready():
    if not database_ready():
        return JSONResponse(status_code=503, content=NotReadyStatus().model_dump())
    return ReadyStatus()


def _create_app():
    instance = FastAPI(title='Nur Path', version='0.1.0')
    instance.include_router(account_router)
    instance.include_router(health)
    return instance


def create_development_app():
    """Explicit Uvicorn factory for the authorized Neon child branch only."""
    if os.environ.get('NP_ENV') != 'development' or os.environ.get('NP_ACCOUNT_RUNTIME_ENABLED') != '1':
        raise ValueError('account runtime disabled')

    from sqlalchemy.engine import URL
    from app.account_runtime import build_development_account_service
    from app.account_store import IDENTITY_LOGIN, MEMBER_LOGIN
    from app.database_config import REQUIRED_QUERY

    host = 'ep-blue-hat-bbcq2heq.c-15.us-east-1.aws.neon.tech'
    auth = 'https://ep-blue-hat-bbcq2heq.neonauth.c-15.us-east-1.aws.neon.tech/neondb/auth'

    def runtime_url(role, secret_name):
        password = os.environ.get(secret_name)
        if not password:
            raise ValueError('account runtime configuration rejected')
        return URL.create('postgresql+psycopg', username=role, password=password,
                          host=host, port=5432, database='neondb',
                          query=REQUIRED_QUERY).render_as_string(hide_password=False)

    instance = _create_app()
    instance.state.account_service = build_development_account_service(
        environment='development', enabled=True, auth_url=auth, expected_auth_url=auth,
        identity_url=runtime_url(IDENTITY_LOGIN, 'NP_NEON_IDENTITY_PASSWORD'),
        member_url=runtime_url(MEMBER_LOGIN, 'NP_NEON_MEMBER_PASSWORD'),
        expected_host=host, expected_database='neondb')
    return instance


app = _create_app()
