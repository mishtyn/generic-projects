import os

from fastapi import Request, status
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from starlette.middleware.base import BaseHTTPMiddleware


class Account(BaseModel):
    id: int = Field(alias='account_id')
    tariff_id: int


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        """Append user with permissions to request scope."""

        if os.getenv(
            "ENVIRONMENT", "production"
        ) == "development" and request.url.path in ("/api/docs", "/api/openapi.json"):
            return await call_next(request)

        try:
            # TODO: make schema here
            user_data = request.session.get("user", {})
            if not user_data:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Not authorized"},
                )
            request.state.account = Account(**user_data)
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Not authorized"},
            )
        return await call_next(request)
