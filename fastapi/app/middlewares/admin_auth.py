import uuid

from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from sqlalchemy.orm import Session

from app.db import SessionLocal, models
from app.settings import settings
from app.crud.account import update_account_by_email
from app.services.password_auth_service import verify_password


class AdminAuthMiddleware(AuthenticationBackend):
    def _verify_login_as_staff_account(
        self, session: Session, email: str, password: str
    ) -> models.Accounts | None:
        account_model = update_account_by_email(session, email)
        if (
            account_model
            and account_model.is_staff
            and verify_password(password, account_model.password)
        ):
            return account_model

        return

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username, password = form["username"], form["password"]
        token = str(uuid.uuid4())
        if (username, password) == (
            settings.ADMIN_AUTH_LOGIN,
            settings.ADMIN_AUTH_PASSWORD,
        ):
            request.session["token"] = token
            return True

        with SessionLocal() as session:
            staff_account = self._verify_login_as_staff_account(
                session, username, password
            )
            if staff_account:
                request.session["token"] = token
                request.session["account_id"] = staff_account.id
                return True

        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("token")

        if not token:
            return False
        return True
