"""Партнёрский кабинет: регистрация, вход и доступ к материалам.

Регистрация сама по себе ничего не открывает — заявка падает со статусом
pending, доступ выдаёт администратор руками.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Partner, Upload, now
from ..ratelimit import check_honeypot, enforce
from ..schemas import LoginRequest, PartnerOut, PartnerRegisterRequest, TokenOut, UploadOut
from ..security import current_partner, hash_password, make_token, verify_password

router = APIRouter(prefix="/partner", tags=["Кабинет партнёра"])


@router.post("/register", response_model=PartnerOut, status_code=201, summary="Заявка на доступ")
def register(body: PartnerRegisterRequest, request: Request, db: Session = Depends(get_db)) -> PartnerOut:
    check_honeypot(body.website)
    enforce(request, bucket="partner-register", limit=5)
    email = str(body.email).lower()
    if db.scalar(select(Partner).where(Partner.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "На эту почту заявка уже есть")
    partner = Partner(
        email=email,
        company=body.company,
        contact_name=body.contact_name,
        password_hash=hash_password(body.password),
        status="pending",
    )
    db.add(partner)
    db.commit()
    db.refresh(partner)
    return PartnerOut.model_validate(partner)


@router.post("/login", response_model=TokenOut, summary="Вход в кабинет")
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenOut:
    # Отдельный счётчик: подбор пароля не должен съедать лимит обычных заявок.
    enforce(request, bucket="partner-login", limit=15)
    partner = db.scalar(select(Partner).where(Partner.email == str(body.email).lower()))
    if partner is None or not verify_password(body.password, partner.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Неверная почта или пароль")
    if partner.status == "blocked":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Доступ закрыт. Напишите нам, если это ошибка.")
    if partner.status == "pending":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Заявка на рассмотрении — напишем, когда откроем доступ.")
    partner.last_login_at = now()
    db.commit()
    return TokenOut(token=make_token("partner", partner.id), name=partner.company or partner.contact_name,
                    email=partner.email)


@router.get("/me", response_model=PartnerOut, summary="Кто вошёл")
def me(partner: Partner = Depends(current_partner)) -> PartnerOut:
    return PartnerOut.model_validate(partner)


@router.get("/assets", response_model=list[UploadOut], summary="Материалы для операторов")
def assets(partner: Partner = Depends(current_partner), db: Session = Depends(get_db)) -> list[UploadOut]:
    """Партнёр видит и общие файлы, и те, что помечены «только для партнёров»."""
    rows = db.scalars(select(Upload).order_by(Upload.created_at.desc())).all()
    out = []
    for u in rows:
        item = UploadOut.model_validate(u)
        item.url = f"/api/v1/files/{u.stored_name}"
        out.append(item)
    return out


@router.get("/limits", summary="Текущие ограничения приёма заявок")
def limits() -> dict:
    return {"leads_per_hour": settings.leads_per_hour}
