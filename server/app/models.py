"""Таблицы базы.

Содержимое сайта (игры, механики, направления) и всё, что приходит с форм,
живёт здесь. Порядок карточек задаётся полем position, видимость — published,
так что админка ничего не удаляет безвозвратно без нужды.
"""
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)


# --------------------------------------------------------------------------- контент


class Mechanic(TimestampMixin, Base):
    __tablename__ = "mechanics"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    num: Mapped[str] = mapped_column(String(8), default="")
    name: Mapped[str] = mapped_column(String(120))
    short_name: Mapped[str] = mapped_column(String(80), default="")
    kind: Mapped[str] = mapped_column(String(32), default="")
    """kind — какая из нарисованных анимаций играет в карточке: coin, hwfs, pots, smash, shake."""
    description: Mapped[str] = mapped_column(Text, default="")
    position: Mapped[int] = mapped_column(Integer, default=0)
    published: Mapped[bool] = mapped_column(Boolean, default=True)

    games: Mapped[list["Game"]] = relationship(back_populates="mechanic")


class Game(TimestampMixin, Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    mechanic_id: Mapped[int | None] = mapped_column(ForeignKey("mechanics.id", ondelete="SET NULL"))
    rtp: Mapped[str] = mapped_column(String(16), default="")
    max_win: Mapped[str] = mapped_column(String(32), default="")
    volatility: Mapped[int] = mapped_column(Integer, default=3)
    grid: Mapped[str] = mapped_column(String(48), default="")
    lines: Mapped[str] = mapped_column(String(48), default="")
    """lines — чем платит игра: «25 линий», «243 способа», «Кластеры». Строкой, потому что это не всегда число."""
    release: Mapped[str] = mapped_column(String(48), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    """tags — new, soon, high: по ним работают фильтры и плашки на обложке."""
    cover_landscape: Mapped[str] = mapped_column(String(255), default="")
    cover_portrait: Mapped[str] = mapped_column(String(255), default="")
    video: Mapped[str] = mapped_column(String(255), default="")
    video_portrait: Mapped[str] = mapped_column(String(255), default="")
    """video_portrait — вертикальная запись игры для блока рядом с описанием."""
    play_url: Mapped[str] = mapped_column(String(255), default="")
    blocks: Mapped[list] = mapped_column(JSON, default=list)
    """blocks — какие необязательные блоки показывать на странице игры.
    Пустой список значит «как по умолчанию»: так страницы игр, заведённых до
    появления настройки, ничего не теряют."""
    promo_url: Mapped[str] = mapped_column(String(255), default="")
    docs_url: Mapped[str] = mapped_column(String(255), default="")
    certs_url: Mapped[str] = mapped_column(String(255), default="")
    position: Mapped[int] = mapped_column(Integer, default=0)
    published: Mapped[bool] = mapped_column(Boolean, default=True)

    mechanic: Mapped[Mechanic | None] = relationship(back_populates="games")


class CareerRole(TimestampMixin, Base):
    __tablename__ = "career_roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    num: Mapped[str] = mapped_column(String(8), default="")
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    fx_kind: Mapped[str] = mapped_column(String(32), default="")
    """fx_kind — рисунок на карточке: bars, grid, code, prod, sound."""
    position: Mapped[int] = mapped_column(Integer, default=0)
    published: Mapped[bool] = mapped_column(Boolean, default=True)


class SiteSetting(TimestampMixin, Base):
    """Мелочи, которые заказчик меняет руками: дата тизера, почты, тексты кнопок."""

    __tablename__ = "site_settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")


# --------------------------------------------------------------------------- заявки


LEAD_KINDS = ("demo", "subscribe", "contact", "job", "operator")
LEAD_STATUSES = ("new", "in_progress", "done", "spam")


class Lead(Base):
    """Одна строка на каждую отправленную форму. payload хранит поля, своих колонок не заслужившие."""

    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(16), index=True)
    name: Mapped[str] = mapped_column(String(160), default="")
    email: Mapped[str] = mapped_column(String(200), default="", index=True)
    company: Mapped[str] = mapped_column(String(200), default="")
    message: Mapped[str] = mapped_column(Text, default="")
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    game_slug: Mapped[str] = mapped_column(String(64), default="")
    resume_file: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(16), default="new", index=True)
    admin_note: Mapped[str] = mapped_column(Text, default="")
    ip: Mapped[str] = mapped_column(String(64), default="")
    user_agent: Mapped[str] = mapped_column(String(300), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


# --------------------------------------------------------------------------- люди


class AdminUser(TimestampMixin, Base):
    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True)
    name: Mapped[str] = mapped_column(String(160), default="")
    password_hash: Mapped[str] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


PARTNER_STATUSES = ("pending", "active", "blocked")


class Partner(TimestampMixin, Base):
    """Оператор, которому выдали доступ в кабинет. Регистрация сама по себе доступа не даёт."""

    __tablename__ = "partners"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True)
    company: Mapped[str] = mapped_column(String(200), default="")
    contact_name: Mapped[str] = mapped_column(String(160), default="")
    password_hash: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    admin_note: Mapped[str] = mapped_column(Text, default="")
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Upload(Base):
    """Файл, залитый через админку: обложка, арт, пакет для партнёров."""

    __tablename__ = "uploads"
    __table_args__ = (UniqueConstraint("stored_name", name="uq_uploads_stored_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    stored_name: Mapped[str] = mapped_column(String(255))
    original_name: Mapped[str] = mapped_column(String(255), default="")
    content_type: Mapped[str] = mapped_column(String(120), default="")
    size: Mapped[int] = mapped_column(Integer, default=0)
    kind: Mapped[str] = mapped_column(String(32), default="image")
    width: Mapped[int] = mapped_column(Integer, default=0)
    height: Mapped[int] = mapped_column(Integer, default=0)
    partners_only: Mapped[bool] = mapped_column(Boolean, default=False)
    title: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
