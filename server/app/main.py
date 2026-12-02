"""Точка входа.

Один сервис отдаёт три вещи: публичное API для сайта, кабинет партнёра и
саму админку как статическую страницу по адресу /admin. Отдельный хостинг
админке не нужен, и CORS между ней и API не возникает — домен один.
"""
import logging

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .db import SessionLocal, engine
from .routers import admin, content, leads, partner
from .seed import init_db, seed

log = logging.getLogger("illuminator")

ADMIN_DIR = (__file__ and __import__("pathlib").Path(__file__).resolve().parent.parent / "admin")

app = FastAPI(
    title="Illuminator API",
    description="Заявки с сайта, каталог игр и кабинет партнёров.",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

API = "/api/v1"
app.include_router(content.router, prefix=API)
app.include_router(leads.router, prefix=API)
app.include_router(partner.router, prefix=API)
app.include_router(admin.router, prefix=API)


@app.on_event("startup")
def _startup() -> None:
    init_db(engine)
    with SessionLocal() as db:
        report = seed(db)
    if any(report.values()):
        log.warning("База наполнена: %s", report)
    if settings.secret_key.startswith("dev-secret") or settings.admin_password == "admin":
        log.warning("Внимание: стоят пароли по умолчанию. Задайте ILLU_SECRET_KEY и ILLU_ADMIN_PASSWORD.")


@app.get("/api/health", tags=["Служебное"], summary="Жив ли сервис")
def health() -> dict:
    return {"ok": True, "version": app.version}


@app.get(f"{API}/files/{{name}}", tags=["Файлы"], summary="Отдать загруженный файл")
def get_file(name: str) -> FileResponse:
    """Только плоские имена: ../ в пути сюда не пролезет."""
    if "/" in name or "\\" in name or name.startswith("."):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Некорректное имя файла")
    path = settings.uploads_dir / name
    if not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Файл не найден")
    return FileResponse(path, headers={"Cache-Control": "public, max-age=604800"})


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse("/admin/")


if ADMIN_DIR.is_dir():
    app.mount("/admin", StaticFiles(directory=ADMIN_DIR, html=True), name="admin")
