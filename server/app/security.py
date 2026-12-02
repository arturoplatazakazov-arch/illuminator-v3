"""Пароли и токены входа.

Пароль хранится только как bcrypt-хеш. Токен — подписанная строка с временем
жизни: сервер ничего не помнит о сессиях, подпись проверяется на лету.
"""
import bcrypt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import AdminUser, Partner

_bearer = HTTPBearer(auto_error=False)


def hash_password(raw: str) -> str:
    return bcrypt.hashpw(raw.encode(), bcrypt.gensalt()).decode()


def verify_password(raw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(raw.encode(), hashed.encode())
    except ValueError:
        return False


def _serializer(audience: str) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.secret_key, salt=f"illuminator-{audience}")


def make_token(audience: str, subject_id: int) -> str:
    return _serializer(audience).dumps({"id": subject_id})


def read_token(audience: str, token: str) -> int | None:
    try:
        data = _serializer(audience).loads(token, max_age=settings.token_ttl_hours * 3600)
    except (BadSignature, SignatureExpired):
        return None
    return data.get("id")


def _deny(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail, {"WWW-Authenticate": "Bearer"})


def _token_from(request: Request, creds: HTTPAuthorizationCredentials | None) -> str | None:
    """Токен приходит либо в заголовке Authorization, либо в cookie — админке так удобнее."""
    if creds and creds.scheme.lower() == "bearer":
        return creds.credentials
    return request.cookies.get("illu_token")


def current_admin(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> AdminUser:
    token = _token_from(request, creds)
    if not token:
        raise _deny("Нужен вход в админку")
    admin_id = read_token("admin", token)
    if admin_id is None:
        raise _deny("Срок входа истёк, войдите заново")
    admin = db.get(AdminUser, admin_id)
    if admin is None or not admin.is_active:
        raise _deny("Учётная запись отключена")
    return admin


def current_partner(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> Partner:
    token = _token_from(request, creds)
    if not token:
        raise _deny("Нужен вход в кабинет")
    partner_id = read_token("partner", token)
    if partner_id is None:
        raise _deny("Срок входа истёк, войдите заново")
    partner = db.get(Partner, partner_id)
    if partner is None:
        raise _deny("Учётная запись не найдена")
    if partner.status != "active":
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Доступ ещё не выдан. Мы напишем, когда откроем кабинет."
            if partner.status == "pending"
            else "Доступ закрыт. Напишите нам, если это ошибка.",
        )
    return partner
