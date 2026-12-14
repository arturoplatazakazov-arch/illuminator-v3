"""Публичный контент сайта: то, что страница запрашивает при загрузке."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import CareerRole, Game, Mechanic, SiteSetting
from ..schemas import CareerRoleOut, ContentOut, GameOut, MechanicOut

router = APIRouter(tags=["Контент"])


def game_out(g: Game) -> GameOut:
    mech = g.mechanic.name if g.mechanic else ""
    short = (g.mechanic.short_name or g.mechanic.name) if g.mechanic else ""
    return GameOut(
        id=g.id,
        slug=g.slug,
        name=g.name,
        mech=mech,
        mech_short=short,
        rtp=g.rtp,
        max_win=g.max_win,
        volatility=g.volatility,
        grid=g.grid,
        lines=g.lines,
        release=g.release,
        description=g.description,
        tags=list(g.tags or []),
        cover_landscape=g.cover_landscape,
        cover_portrait=g.cover_portrait,
        video=g.video,
        video_portrait=g.video_portrait,
        play_url=g.play_url,
        blocks=list(g.blocks or []),
        promo_url=g.promo_url,
        docs_url=g.docs_url,
        certs_url=g.certs_url,
        position=g.position,
        mechanic_id=g.mechanic_id,
        published=g.published,
    )


@router.get("/content", response_model=ContentOut, summary="Весь контент сайта одним запросом")
def get_content(response: Response, db: Session = Depends(get_db)) -> ContentOut:
    """Страница тянет это один раз при загрузке, поэтому отдаём всё вместе."""
    games = db.scalars(
        select(Game).where(Game.published.is_(True)).order_by(Game.position, Game.id)
    ).all()
    mechanics = db.scalars(
        select(Mechanic).where(Mechanic.published.is_(True)).order_by(Mechanic.position, Mechanic.id)
    ).all()
    careers = db.scalars(
        select(CareerRole).where(CareerRole.published.is_(True)).order_by(CareerRole.position, CareerRole.id)
    ).all()
    settings_rows = db.scalars(select(SiteSetting)).all()

    # Минута кеша: контент меняется редко, а заходов на главную много.
    response.headers["Cache-Control"] = "public, max-age=60"
    return ContentOut(
        games=[game_out(g) for g in games],
        mechanics=[MechanicOut.model_validate(m) for m in mechanics],
        careers=[CareerRoleOut.model_validate(c) for c in careers],
        settings={row.key: row.value for row in settings_rows},
    )
