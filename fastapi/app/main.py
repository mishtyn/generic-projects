import logging

import logfire

from app.settings import settings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.db import engine
from app.middlewares.admin_auth import AdminAuthMiddleware
from app.middlewares.auth import AuthMiddleware

app = FastAPI(title="LINKIFY")


if settings.ENVIRONMENT in (
    EnvironmentEnum.production,
    EnvironmentEnum.preproduction,
) and settings.LOGFIRE_TOKEN:
    logfire.configure(
        service_name="server",
        token=settings.LOGFIRE_TOKEN,
        environment=settings.ENVIRONMENT.value,
    )

    logging.getLogger().addHandler(logfire.LogfireLoggingHandler())

    logfire.instrument_fastapi(app)
    logfire.instrument_sqlalchemy(engine=engine)

authentication_backend = AdminAuthMiddleware(secret_key="E9zQd1rlMO")
origins = [
    "http://0.0.0.0:8000",
]
app.add_middleware(SessionMiddleware, secret_key="E9zQd1rlMO")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["127.0.0.1", "localhost"])


api_app = FastAPI(title="API", openapi_url="/openapi.json")
api_app.add_middleware(AuthMiddleware)



