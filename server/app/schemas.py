"""Формы запросов и ответов. Pydantic заодно чистит и проверяет то, что прислал браузер."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------------------------------- контент наружу


class MechanicOut(ORM):
    id: int
    slug: str
    num: str
    name: str
    short_name: str
    kind: str
    description: str
    position: int
    published: bool = True


class GameOut(ORM):
    id: int
    slug: str
    name: str
    mech: str = ""
    mech_short: str = ""
    rtp: str
    max_win: str
    volatility: int
    grid: str
    lines: str = ""
    release: str
    description: str
    tags: list[str]
    cover_landscape: str
    cover_portrait: str
    video: str
    video_portrait: str = ""
    play_url: str
    blocks: list[str] = []
    promo_url: str = ""
    docs_url: str = ""
    certs_url: str = ""
    position: int
    mechanic_id: int | None = None
    published: bool = True


class CareerRoleOut(ORM):
    id: int
    num: str
    title: str
    description: str
    fx_kind: str
    position: int
    published: bool = True


class ContentOut(BaseModel):
    games: list[GameOut]
    mechanics: list[MechanicOut]
    careers: list[CareerRoleOut]
    settings: dict[str, str]


# --------------------------------------------------------------------------- формы сайта


class LeadBase(BaseModel):
    email: EmailStr
    name: str = Field("", max_length=160)
    company: str = Field("", max_length=200)
    message: str = Field("", max_length=4000)
    website: str = Field("", max_length=200)
    """website — ловушка для ботов: поле спрятано, человек его не заполняет."""


class DemoRequest(LeadBase):
    game: str = Field("", max_length=64)


class SubscribeRequest(BaseModel):
    email: EmailStr
    game: str = Field("", max_length=64)
    website: str = Field("", max_length=200)


class ContactRequest(LeadBase):
    pass


class OperatorRequest(LeadBase):
    topic: str = Field("", max_length=40)


class LeadAccepted(BaseModel):
    ok: bool = True
    id: int
    message: str


# --------------------------------------------------------------------------- вход


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class TokenOut(BaseModel):
    token: str
    name: str = ""
    email: str = ""


class PartnerRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)
    company: str = Field("", max_length=200)
    contact_name: str = Field("", max_length=160)
    website: str = Field("", max_length=200)


class PartnerOut(ORM):
    id: int
    email: str
    company: str
    contact_name: str
    status: str
    created_at: datetime
    last_login_at: datetime | None = None
    admin_note: str = ""


# --------------------------------------------------------------------------- админка


class LeadOut(ORM):
    id: int
    kind: str
    name: str
    email: str
    company: str
    message: str
    payload: dict
    game_slug: str
    resume_file: str
    status: str
    admin_note: str
    ip: str
    created_at: datetime


class LeadPatch(BaseModel):
    status: str | None = None
    admin_note: str | None = None

    @field_validator("status")
    @classmethod
    def _known_status(cls, v: str | None) -> str | None:
        from .models import LEAD_STATUSES

        if v is not None and v not in LEAD_STATUSES:
            raise ValueError(f"статус должен быть одним из {LEAD_STATUSES}")
        return v


class MechanicIn(BaseModel):
    slug: str = Field(min_length=1, max_length=64)
    num: str = ""
    name: str = Field(min_length=1, max_length=120)
    short_name: str = ""
    kind: str = ""
    description: str = ""
    position: int = 0
    published: bool = True


class GameIn(BaseModel):
    slug: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=160)
    mechanic_id: int | None = None
    rtp: str = ""
    max_win: str = ""
    volatility: int = 3
    grid: str = ""
    lines: str = ""
    release: str = ""
    description: str = ""
    tags: list[str] = Field(default_factory=list)
    cover_landscape: str = ""
    cover_portrait: str = ""
    video: str = ""
    video_portrait: str = ""
    play_url: str = ""
    blocks: list[str] = Field(default_factory=list)
    promo_url: str = ""
    docs_url: str = ""
    certs_url: str = ""
    position: int = 0
    published: bool = True


class CareerRoleIn(BaseModel):
    num: str = ""
    title: str = Field(min_length=1, max_length=120)
    description: str = ""
    fx_kind: str = ""
    position: int = 0
    published: bool = True


class UploadOut(ORM):
    id: int
    stored_name: str
    original_name: str
    content_type: str
    size: int
    kind: str
    width: int
    height: int
    partners_only: bool
    title: str
    created_at: datetime
    url: str = ""


class SettingIn(BaseModel):
    key: str = Field(min_length=1, max_length=64)
    value: str = ""


class StatsOut(BaseModel):
    leads_total: int
    leads_new: int
    by_kind: dict[str, int]
    partners_pending: int
    games: int
