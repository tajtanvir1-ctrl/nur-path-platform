from typing import Literal

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.readiness import database_ready
from app.account_api import router as account_router

app = FastAPI(title='Nur Path', version='0.1.0')
app.include_router(account_router)


class LiveStatus(BaseModel):
    status: Literal['alive'] = 'alive'


class ReadyStatus(BaseModel):
    status: Literal['ready'] = 'ready'


class NotReadyStatus(BaseModel):
    status: Literal['not_ready'] = 'not_ready'


@app.get('/api/v1/health/live', response_model=LiveStatus)
def live() -> LiveStatus:
    return LiveStatus()


@app.get('/api/v1/health/ready', response_model=ReadyStatus,
         responses={503: {'model': NotReadyStatus, 'description': 'Database not ready'}})
def ready():
    if not database_ready():
        return JSONResponse(status_code=503, content=NotReadyStatus().model_dump())
    return ReadyStatus()
