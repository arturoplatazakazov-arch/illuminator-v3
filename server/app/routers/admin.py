"""Админка: вход, правка каталога, заявки, загрузка файлов и доступы партнёров."""
import io
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import (
    PARTNER_STATUSES,
    AdminUser,
    CareerRole,
    Game,
    Lead,
    Mechanic,
    Partner,
    SiteSetting,
    Upload,
    now,
)
from ..ratelimit import enforce
from ..schemas import (
    CareerRoleIn,
    CareerRoleOut,
    GameIn,
    GameOut,
    LeadOut,
    LeadPatch,
    LoginRequest,
    MechanicIn,
    MechanicOut,
    PartnerOut,
    SettingIn,
    StatsOut,
    TokenOut,
    UploadOut,
)
from ..security import current_admin, make_token, verify_password
from .content import game_out

router = APIRouter(prefix="/admin", tags=["Админка"])

IMAGE_TYPES = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/svg+xml": ".svg"}
VIDEO_TYPES = {"video/mp4": ".mp4", "video/webm": ".webm"}
OTHER_TYPES = {"application/zip": ".zip", "application/pdf": ".pdf"}


# --------------------------------------------------------------------------- вход


@router.post("/login", response_model=TokenOut, summary="Вход администратора")
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenOut:
    enforce(request, bucket="admin-login", limit=15)
    admin = db.scalar(select(AdminUser).where(AdminUser.email == str(body.email).lower()))
    if admin is None or not admin.is_active or not verify_password(body.password, admin.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Неверная почта или пароль")
    admin.last_login_at = now()
    db.commit()
    return TokenOut(token=make_token("admin", admin.id), name=admin.name, email=admin.email)


@router.get("/me", response_model=TokenOut, summary="Проверить, что токен ещё живой")
def me(admin: AdminUser = Depends(current_admin)) -> TokenOut:
    return TokenOut(token="", name=admin.name, email=admin.email)


@router.get("/stats", response_model=StatsOut, summary="Короткая сводка для главной админки")
def stats(_: AdminUser = Depends(current_admin), db: Session = Depends(get_db)) -> StatsOut:
    by_kind = dict(db.execute(select(Lead.kind, func.count()).group_by(Lead.kind)).all())
    return StatsOut(
        leads_total=db.scalar(select(func.count()).select_from(Lead)) or 0,
        leads_new=db.scalar(select(func.count()).select_from(Lead).where(Lead.status == "new")) or 0,
        by_kind={str(k): int(v) for k, v in by_kind.items()},
        partners_pending=db.scalar(
            select(func.count()).select_from(Partner).where(Partner.status == "pending")
        ) or 0,
        games=db.scalar(select(func.count()).select_from(Game)) or 0,
    )


# --------------------------------------------------------------------------- заявки


@router.get("/leads", response_model=list[LeadOut], summary="Список заявок")
def list_leads(
    _: AdminUser = Depends(current_admin),
    db: Session = Depends(get_db),
    kind: str | None = None,
    lead_status: str | None = None,
    limit: int = 200,
    offset: int = 0,
) -> list[LeadOut]:
    q = select(Lead).order_by(Lead.created_at.desc())
    if kind:
        q = q.where(Lead.kind == kind)
    if lead_status:
        q = q.where(Lead.status == lead_status)
    rows = db.scalars(q.limit(min(limit, 500)).offset(offset)).all()
    return [LeadOut.model_validate(r) for r in rows]


@router.patch("/leads/{lead_id}", response_model=LeadOut, summary="Пометить заявку")
def patch_lead(
    lead_id: int,
    body: LeadPatch,
    _: AdminUser = Depends(current_admin),
    db: Session = Depends(get_db),
) -> LeadOut:
    lead = db.get(Lead, lead_id)
    if lead is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заявка не найдена")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(lead, field, value)
    db.commit()
    db.refresh(lead)
    return LeadOut.model_validate(lead)


@router.get("/leads/{lead_id}/resume", summary="Скачать резюме соискателя")
def download_resume(
    lead_id: int, _: AdminUser = Depends(current_admin), db: Session = Depends(get_db)
) -> FileResponse:
    """Резюме лежат вне публичной папки и отдаются только после входа в админку."""
    lead = db.get(Lead, lead_id)
    if lead is None or not lead.resume_file:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Файла нет")
    path = settings.resumes_dir / lead.resume_file
    if not path.exists():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Файл потерялся на диске")
    nice = (lead.payload or {}).get("resume_name") or lead.resume_file
    return FileResponse(path, filename=nice)


@router.delete("/leads/{lead_id}", status_code=204, summary="Удалить заявку")
def delete_lead(lead_id: int, _: AdminUser = Depends(current_admin), db: Session = Depends(get_db)) -> None:
    lead = db.get(Lead, lead_id)
    if lead is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заявка не найдена")
    if lead.resume_file:
        (settings.resumes_dir / lead.resume_file).unlink(missing_ok=True)
    db.delete(lead)
    db.commit()


# --------------------------------------------------------------------------- каталог


def _crud(name: str, model, schema_in, schema_out, out=lambda row: None):
    """Четыре одинаковых набора роутов различаются только моделью, поэтому собираем их генератором."""

    def to_out(row):
        return out(row) or schema_out.model_validate(row)

    @router.get(f"/{name}", response_model=list[schema_out], summary=f"Список: {name}")
    def _list(_: AdminUser = Depends(current_admin), db: Session = Depends(get_db)):
        rows = db.scalars(select(model).order_by(model.position, model.id)).all()
        return [to_out(r) for r in rows]

    @router.post(f"/{name}", response_model=schema_out, status_code=201, summary=f"Создать: {name}")
    def _create(body: schema_in, _: AdminUser = Depends(current_admin), db: Session = Depends(get_db)):
        row = model(**body.model_dump())
        db.add(row)
        try:
            db.commit()
        except Exception as exc:  # уникальный slug — самая частая причина
            db.rollback()
            raise HTTPException(status.HTTP_409_CONFLICT, f"Не удалось сохранить: {exc.__class__.__name__}")
        db.refresh(row)
        return to_out(row)

    @router.put(f"/{name}/{{row_id}}", response_model=schema_out, summary=f"Изменить: {name}")
    def _update(row_id: int, body: schema_in, _: AdminUser = Depends(current_admin),
                db: Session = Depends(get_db)):
        row = db.get(model, row_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Запись не найдена")
        for field, value in body.model_dump().items():
            setattr(row, field, value)
        db.commit()
        db.refresh(row)
        return to_out(row)

    @router.delete(f"/{name}/{{row_id}}", status_code=204, summary=f"Удалить: {name}")
    def _delete(row_id: int, _: AdminUser = Depends(current_admin), db: Session = Depends(get_db)):
        row = db.get(model, row_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Запись не найдена")
        db.delete(row)
        db.commit()


_crud("games", Game, GameIn, GameOut, out=game_out)
_crud("mechanics", Mechanic, MechanicIn, MechanicOut)
_crud("careers", CareerRole, CareerRoleIn, CareerRoleOut)


# --------------------------------------------------------------------------- файлы


@router.get("/uploads", response_model=list[UploadOut], summary="Что уже загружено")
def list_uploads(_: AdminUser = Depends(current_admin), db: Session = Depends(get_db)) -> list[UploadOut]:
    rows = db.scalars(select(Upload).order_by(Upload.created_at.desc())).all()
    result = []
    for u in rows:
        item = UploadOut.model_validate(u)
        item.url = f"/api/v1/files/{u.stored_name}"
        result.append(item)
    return result


@router.post("/uploads", response_model=UploadOut, status_code=201, summary="Загрузить файл")
async def create_upload(
    _: AdminUser = Depends(current_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    title: str = Form(""),
    kind: str = Form(""),
    partners_only: bool = Form(False),
) -> UploadOut:
    ctype = file.content_type or ""
    ext = IMAGE_TYPES.get(ctype) or VIDEO_TYPES.get(ctype) or OTHER_TYPES.get(ctype)
    if ext is None:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "Принимаем PNG, JPEG, WebP, SVG, MP4, WebM, ZIP и PDF",
        )
    data = await file.read()
    # Видео-превью тяжелее обложек, поэтому у него свой лимит.
    limit_mb = settings.max_video_mb if ctype in VIDEO_TYPES else settings.max_upload_mb
    if len(data) > limit_mb * 1024 * 1024:
        raise HTTPException(
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, f"Файл больше {limit_mb} МБ"
        )

    width = height = 0
    if ctype in IMAGE_TYPES and ctype != "image/svg+xml":
        # Размер пригодится админке, чтобы показать, подходит ли обложка под слот.
        try:
            from PIL import Image

            with Image.open(io.BytesIO(data)) as im:
                width, height = im.size
        except Exception:
            width = height = 0

    stored = f"{uuid.uuid4().hex}{ext}"
    Path(settings.uploads_dir / stored).write_bytes(data)
    row = Upload(
        stored_name=stored,
        original_name=(file.filename or "")[:255],
        content_type=ctype,
        size=len(data),
        kind=kind or ("video" if ctype in VIDEO_TYPES else "image"),
        width=width,
        height=height,
        partners_only=partners_only,
        title=title[:200],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    item = UploadOut.model_validate(row)
    item.url = f"/api/v1/files/{row.stored_name}"
    return item


@router.delete("/uploads/{upload_id}", status_code=204, summary="Удалить файл")
def delete_upload(upload_id: int, _: AdminUser = Depends(current_admin),
                  db: Session = Depends(get_db)) -> None:
    row = db.get(Upload, upload_id)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Файл не найден")
    (settings.uploads_dir / row.stored_name).unlink(missing_ok=True)
    db.delete(row)
    db.commit()


# --------------------------------------------------------------------------- партнёры и настройки


@router.get("/partners", response_model=list[PartnerOut], summary="Заявки и доступы операторов")
def list_partners(_: AdminUser = Depends(current_admin), db: Session = Depends(get_db)) -> list[PartnerOut]:
    rows = db.scalars(select(Partner).order_by(Partner.created_at.desc())).all()
    return [PartnerOut.model_validate(r) for r in rows]


@router.patch("/partners/{partner_id}", response_model=PartnerOut, summary="Выдать или закрыть доступ")
def patch_partner(
    partner_id: int,
    new_status: str | None = None,
    note: str | None = None,
    _: AdminUser = Depends(current_admin),
    db: Session = Depends(get_db),
) -> PartnerOut:
    partner = db.get(Partner, partner_id)
    if partner is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Партнёр не найден")
    if new_status is not None:
        if new_status not in PARTNER_STATUSES:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"Статус из {PARTNER_STATUSES}")
        partner.status = new_status
    if note is not None:
        partner.admin_note = note
    db.commit()
    db.refresh(partner)
    return PartnerOut.model_validate(partner)


@router.get("/settings", summary="Настройки сайта")
def get_settings_rows(_: AdminUser = Depends(current_admin), db: Session = Depends(get_db)) -> dict:
    return {row.key: row.value for row in db.scalars(select(SiteSetting)).all()}


@router.put("/settings", summary="Изменить настройку")
def put_setting(body: SettingIn, _: AdminUser = Depends(current_admin),
                db: Session = Depends(get_db)) -> dict:
    row = db.get(SiteSetting, body.key)
    if row is None:
        row = SiteSetting(key=body.key, value=body.value)
        db.add(row)
    else:
        row.value = body.value
    db.commit()
    return {"key": body.key, "value": body.value}
