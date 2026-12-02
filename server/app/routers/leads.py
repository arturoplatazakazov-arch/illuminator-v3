"""Приём форм: демо, подписка на релиз, контакты и отклик на вакансию.

Каждая форма ограничена по IP и прикрыта скрытым полем-ловушкой. Ответ всегда
один и тот же по форме, чтобы фронту не приходилось разбирать частные случаи.
"""
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Lead
from ..ratelimit import check_honeypot, enforce
from ..schemas import ContactRequest, DemoRequest, LeadAccepted, OperatorRequest, SubscribeRequest

router = APIRouter(prefix="/leads", tags=["Заявки"])

RESUME_TYPES = {
    "application/pdf": ".pdf",
    "application/msword": ".doc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")


def _save(db: Session, request: Request, ip: str, **fields) -> Lead:
    lead = Lead(ip=ip, user_agent=request.headers.get("user-agent", "")[:300], **fields)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.post("/demo", response_model=LeadAccepted, summary="Запрос демо по конкретной игре")
def request_demo(body: DemoRequest, request: Request, db: Session = Depends(get_db)) -> LeadAccepted:
    check_honeypot(body.website)
    ip = enforce(request)
    lead = _save(
        db,
        request,
        ip,
        kind="demo",
        name=body.name,
        email=str(body.email),
        company=body.company,
        message=body.message,
        game_slug=body.game,
    )
    return LeadAccepted(id=lead.id, message="Запрос отправлен — пришлём ссылку на демо в течение дня.")


@router.post("/subscribe", response_model=LeadAccepted, summary="Подписка на релиз игры")
def subscribe(body: SubscribeRequest, request: Request, db: Session = Depends(get_db)) -> LeadAccepted:
    check_honeypot(body.website)
    ip = enforce(request)
    lead = _save(db, request, ip, kind="subscribe", email=str(body.email), game_slug=body.game)
    return LeadAccepted(id=lead.id, message="Готово — сообщим первыми, как только игра выйдет.")


@router.post("/contact", response_model=LeadAccepted, summary="Сообщение из блока контактов")
def contact(body: ContactRequest, request: Request, db: Session = Depends(get_db)) -> LeadAccepted:
    check_honeypot(body.website)
    ip = enforce(request)
    lead = _save(
        db,
        request,
        ip,
        kind="contact",
        name=body.name,
        email=str(body.email),
        company=body.company,
        message=body.message,
    )
    return LeadAccepted(id=lead.id, message="Письмо у нас — ответим в течение рабочего дня.")


@router.post("/operator", response_model=LeadAccepted, summary="Сообщение из кабинета оператора")
def operator(body: OperatorRequest, request: Request, db: Session = Depends(get_db)) -> LeadAccepted:
    """Та же форма, что и контакты, но из кабинета и с пометкой, кому адресовано."""
    check_honeypot(body.website)
    ip = enforce(request)
    lead = _save(
        db,
        request,
        ip,
        kind="operator",
        name=body.name,
        email=str(body.email),
        company=body.company,
        message=body.message,
        payload={"topic": body.topic},
    )
    return LeadAccepted(id=lead.id, message="Сообщение у нас — ответим в течение рабочего дня.")


@router.post("/job", response_model=LeadAccepted, summary="Отклик на вакансию с резюме")
async def job_application(
    request: Request,
    db: Session = Depends(get_db),
    name: str = Form(..., max_length=160),
    email: str = Form(..., max_length=200),
    contact: str = Form("", max_length=160),
    city: str = Form("", max_length=160),
    role: str = Form("", max_length=120),
    level: str = Form("", max_length=60),
    experience: str = Form("", max_length=60),
    formats: str = Form("", max_length=200),
    link: str = Form("", max_length=300),
    salary: str = Form("", max_length=120),
    message: str = Form("", max_length=4000),
    website: str = Form(""),
    resume: UploadFile | None = File(None),
) -> LeadAccepted:
    """Анкета приходит как multipart, потому что вместе с полями едет файл резюме."""
    check_honeypot(website)
    ip = enforce(request)
    if not EMAIL_RE.match(email):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Проверьте адрес почты")

    stored = ""
    if resume is not None and resume.filename:
        ext = RESUME_TYPES.get(resume.content_type or "")
        if ext is None:
            raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Резюме принимаем в PDF, DOC или DOCX")
        data = await resume.read()
        if len(data) > settings.max_resume_mb * 1024 * 1024:
            raise HTTPException(
                status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                f"Файл больше {settings.max_resume_mb} МБ",
            )
        stored = f"{uuid.uuid4().hex}{ext}"
        Path(settings.resumes_dir / stored).write_bytes(data)

    lead = _save(
        db,
        request,
        ip,
        kind="job",
        name=name,
        email=email,
        message=message,
        resume_file=stored,
        payload={
            "contact": contact,
            "city": city,
            "role": role,
            "level": level,
            "experience": experience,
            "formats": [f for f in formats.split(",") if f],
            "link": link,
            "salary": salary,
            "resume_name": (resume.filename if resume else ""),
        },
    )
    return LeadAccepted(id=lead.id, message="Анкета у нас — читаем каждую и отвечаем в течение 5 рабочих дней.")
