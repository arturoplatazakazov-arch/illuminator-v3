"""Ограничение по IP и ловушка для ботов.

Счётчики живут в памяти процесса: для одного инстанса этого достаточно, а при
переезде на несколько реплик сюда подставляется Redis, не меняя вызовов.
"""
import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request, status

from .config import settings

_hits: dict[str, deque[float]] = defaultdict(deque)
_lock = Lock()
WINDOW = 3600.0


def client_ip(request: Request) -> str:
    """За прокси (Railway, nginx) реальный адрес приходит в X-Forwarded-For."""
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def enforce(request: Request, bucket: str = "leads", limit: int | None = None) -> str:
    """Бросает 429, если с адреса уже пришло слишком много заявок за час."""
    limit = limit if limit is not None else settings.leads_per_hour
    ip = client_ip(request)
    key = f"{bucket}:{ip}"
    cutoff = time.monotonic() - WINDOW
    with _lock:
        q = _hits[key]
        while q and q[0] < cutoff:
            q.popleft()
        if len(q) >= limit:
            wait = int((q[0] + WINDOW - time.monotonic()) / 60) + 1
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                f"Слишком много заявок с одного адреса. Попробуйте через {wait} мин.",
            )
        q.append(time.monotonic())
    return ip


def check_honeypot(value: str | None) -> None:
    """Скрытое поле, которое человек не видит и не заполняет, а бот заполняет всегда."""
    if value:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Заявка отклонена")
