"""Первичное наполнение базы тем, что сейчас зашито в index.html.

Запускается один раз при пустой базе, поэтому после переезда на API сайт
выглядит ровно так же, как сейчас, и правки начинаются с готового каталога.
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import settings
from .models import AdminUser, Base, CareerRole, Game, Mechanic, SiteSetting
from .security import hash_password

MECHANICS = [
    ("coin-collector", "01", "Coin Collector", "", "coin",
     "Коллектор выходит на поле и забирает номинал всех монет разом. За один бонус может сработать дважды."),
    ("hw-in-free-spins", "02", "Hold & Win inside Free Spins", "H&W in Free Spins", "hwfs",
     "Hold & Win запускается прямо внутри раунда фриспинов — бонус внутри бонуса, без возврата в базовую игру."),
    ("jackpot-pots", "03", "Persistent Jackpot Pots", "Jackpot Pots", "pots",
     "Три горшка копят прогресс между спинами, у каждого свой джекпот. Заполнить все три за один бонус — выпадет Grand."),
    ("smash-n-stash", "04", "Smash ’n’ Stash", "", "smash",
     "В краш-бонусе можно продолжать и увеличивать множитель или забрать накопленное до того, как оно сгорит."),
    ("the-shakedown", "05", "The Shakedown", "", "shake",
     "Автомат встряхивается — и проигрышный спин превращается в выигрышный."),
]

GAMES = [
    ("volt", "Volt Coins", "coin-collector", "96.4%", "x5 000", 4, "5×3", "Октябрь 2026", ["new", "high"],
     "Электрические монеты копятся на барабанах, а коллектор забирает их номинал разом — и может выйти дважды за бонус."),
    ("joker", "Neon Joker Spins", "hw-in-free-spins", "96.1%", "x4 000", 3, "5×3", "Ноябрь 2026", ["new"],
     "Неоновый джокер запускает Hold & Win прямо внутри фриспинов — бонус внутри бонуса, без возврата в базовую игру."),
    ("savannah", "Savannah Kings", "jackpot-pots", "96.2%", "x10 000", 5, "6×4", "Декабрь 2026", ["new", "high"],
     "Три сосуда у водопоя копят прогресс от спина к спину. Собрать все три за бонус — забрать Grand."),
    ("olympus", "Olympus Thunder", "the-shakedown", "96.3%", "x15 000", 5, "6×5", "Январь 2027", ["high"],
     "Зевс бьёт по автомату, поле встряхивается — и проигрышный спин оборачивается выигрышным."),
    ("sugar", "Sugar Blast", "smash-n-stash", "96.5%", "x5 000", 3, "7×7", "Февраль 2027", [],
     "Конфеты взрываются кластерами: разгоняйте множитель дальше или забирайте сладкое, пока оно не сгорело."),
    ("koi", "Golden Koi Fortune", "hw-in-free-spins", "96.6%", "x3 000", 2, "5×3", "Март 2027", [],
     "Карпы остаются на поле, и Hold & Win разворачивается, не прерывая фриспины."),
    ("boom", "Boom Shaft", "smash-n-stash", "96.2%", "x12 000", 5, "6×5", "Q2 2027", ["soon", "high"],
     "Шахта и динамит: взрывайте дальше ради множителя или поднимайтесь с накопленным, пока забой не обвалился."),
    ("rocket", "Rocket Rush 243", "the-shakedown", "96.3%", "x6 000", 4, "5×3", "Q2 2027",
     ["soon", "high"],
     "243 способа выигрыша, а если спин пустой — старт ракеты встряхивает барабаны и переворачивает результат."),
    ("pots", "Pots of Gold", "jackpot-pots", "96.5%", "x2 500", 2, "5×3", "Q3 2027", ["soon"],
     "Радуга ведёт к трём горшкам: у каждого свой джекпот, а все три разом дают Grand."),
    ("samba", "Samba Goal", "coin-collector", "96.4%", "x4 000", 3, "5×4", "Q3 2027", ["soon"],
     "Футбольный карнавал: мяч собирает монеты по полю, а коллектор забивает их номинал одним ударом."),
]

# Описание игры: три абзаца, разделённые пустой строкой. Короткий вариант
# из GAMES остался первым абзацем — по нему узнаём нетронутый текст.
LONG_DESC = {
    "volt": (
        "Электрические монеты копятся на барабанах, а коллектор забирает их номинал разом — и может выйти дважды за бонус."
        "\n\n"
        "Монеты приходят с номиналами от ×1 до ×500 ставки и держатся на поле до конца раунда. Коллектор выходит на пятом барабане, снимает всё, что успело накопиться, и обнуляет счётчик: длинная серия без него не пропадает, а только копится."
        "\n\n"
        "Три скаттера и больше открывают восемь фриспинов, где коллектор появляется чаще, а монеты приходят с множителями. Потолок раунда — ×5 000 ставки, волатильность высокая, и основной вес выплат лежит на бонусе."
    ),
    "joker": (
        "Неоновый джокер запускает Hold & Win прямо внутри фриспинов — бонус внутри бонуса, без возврата в базовую игру."
        "\n\n"
        "Во фриспинах любой джокер превращается в монету, закрепляется на месте и даёт три респина. Каждая новая монета возвращает счётчик к трём, а сами фриспины на это время замирают и продолжаются после того, как поле закроется."
        "\n\n"
        "Полностью закрытое поле отдаёт Grand, частично заполненное — сумму номиналов. Двадцать линий и средняя волатильность держат ровный ритм в базе, а весь размах игры собран в бонусе внутри бонуса."
    ),
    "savannah": (
        "Три сосуда у водопоя копят прогресс от спина к спину. Собрать все три за бонус — забрать Grand."
        "\n\n"
        "Сосуды наполняются символами воды, и прогресс виден прямо на экране: он не сбрасывается между спинами и не сгорает при выходе из игры. Заполненный сосуд отдаёт свой джекпот — Mini, Major или Grand — и начинает копиться заново."
        "\n\n"
        "Поле 6×4 с 4 096 способами выигрыша плюс три накопительных джекпота дают очень высокую волатильность и потолок ×10 000. Игра рассчитана на длинную сессию: ценность накопления раскрывается не на первых вращениях."
    ),
    "olympus": (
        "Зевс бьёт по автомату, поле встряхивается — и проигрышный спин оборачивается выигрышным."
        "\n\n"
        "Выплаты считаются кластерами от восьми символов: отработавшие исчезают, сверху падают новые, и серия идёт, пока складываются совпадения. Если спин закончился пустым, срабатывает удар молнии и поле пересобирается заново."
        "\n\n"
        "Множитель серии растёт с каждым обвалом, а во фриспинах не сбрасывается до конца раунда. Отсюда и потолок ×15 000 — самый высокий в каталоге — и очень высокая волатильность."
    ),
    "sugar": (
        "Конфеты взрываются кластерами: разгоняйте множитель дальше или забирайте сладкое, пока оно не сгорело."
        "\n\n"
        "Поле 7×7 работает без линий: взорванные конфеты пропадают, сверху падают новые, серия продолжается, пока есть совпадения. Каждая ступень краш-бонуса поднимает множитель и вместе с ним риск потерять накопленное."
        "\n\n"
        "Забрать сумму можно на любой ступени — решение остаётся за игроком, а не за математикой. RTP 96,5% самый высокий в линейке, волатильность средняя: игра про частые решения, а не про редкие крупные заносы."
    ),
    "koi": (
        "Карпы остаются на поле, и Hold & Win разворачивается, не прерывая фриспины."
        "\n\n"
        "Попавший на поле карп закрепляется и запускает респины, не тратя оставшиеся вращения. Номиналы на рыбах складываются, а четыре занятых угла поля открывают дополнительные ряды."
        "\n\n"
        "Низкая волатильность и десять линий держат ровный ритм: выплаты приходят часто, потолок скромнее — ×3 000. Удобный вход в линейку для аудитории, которой важна длина сессии."
    ),
    "boom": (
        "Шахта и динамит: взрывайте дальше ради множителя или поднимайтесь с накопленным, пока забой не обвалился."
        "\n\n"
        "Каждый заряд обрушивает часть забоя: символы осыпаются, множитель поднимается на ступень, а порода открывает следующий уровень шахты. Чем глубже спуск, тем выше множитель и тем ближе обвал."
        "\n\n"
        "Подняться с накопленным можно на любой ступени. Потолок ×12 000 и очень высокая волатильность: игра построена на редких, но крупных спусках до самого низа."
    ),
    "rocket": (
        "243 способа выигрыша, а если спин пустой — старт ракеты встряхивает барабаны и переворачивает результат."
        "\n\n"
        "Совпадения считаются слева направо без линий: достаточно одинаковых символов на соседних барабанах. Пустой спин запускает старт ракеты — барабаны встряхиваются, пересобираются, и результат пересчитывается заново, один раз за вращение."
        "\n\n"
        "Встряска работает и в базовой игре, и во фриспинах, где к ней добавляется растущий множитель. Высокая волатильность, потолок ×6 000 и быстрый ритм без длинных пауз."
    ),
    "pots": (
        "Радуга ведёт к трём горшкам: у каждого свой джекпот, а все три разом дают Grand."
        "\n\n"
        "Горшки копят прогресс от спина к спину и не обнуляются, когда игрок выходит из игры. Каждый заполненный отдаёт свой джекпот, а все три, собранные за один бонус, открывают Grand."
        "\n\n"
        "Низкая волатильность и двадцать линий дают частые небольшие выплаты при потолке ×2 500. Самая спокойная игра линейки: вся интрига в том, насколько заполнены горшки."
    ),
    "samba": (
        "Футбольный карнавал: мяч собирает монеты по полю, а коллектор забивает их номинал одним ударом."
        "\n\n"
        "Мяч идёт по полю и подбирает монеты с номиналами, коллектор забирает собранное разом. Во фриспинах мяч остаётся на поле между вращениями, и маршрут продолжается с того места, где закончился."
        "\n\n"
        "Поле 5×4 и сорок линий дают больше совпадений, чем классические 5×3, при средней волатильности и потолке ×4 000. Карнавальная подача и понятная механика — расчёт на широкую аудиторию."
    ),
}

# Готовые демо-сборки: показываются на странице игры. Пусто — страница
# честно пишет, что демо готовится.
DEMOS = {
    "volt": "https://arturoplatazakazov-arch.github.io/demo-slot/volt-coins-v3.html",
    "joker": "https://arturoplatazakazov-arch.github.io/demo-slot/neon-joker-spins-r1.html",
    "savannah": "https://arturoplatazakazov-arch.github.io/demo-slot/savannah-r2.html",
    "olympus": "https://arturoplatazakazov-arch.github.io/demo-slot/olympus-thunder-v2.html",
}

LINES = {
    "volt": "25 линий",
    "joker": "20 линий",
    "savannah": "4 096 способов",
    "olympus": "Кластеры",
    "sugar": "Кластеры",
    "koi": "10 линий",
    "boom": "Кластеры",
    "rocket": "243 способа",
    "pots": "20 линий",
    "samba": "40 линий",
}

CAREERS = [
    ("01", "Гейм-дизайн и математика", "Механики, баланс, RTP и волатильность.", "chart"),
    ("02", "Арт и анимация", "2D/3D-арт, анимация и VFX для наших слотов.", "mesh"),
    ("03", "Разработка и QA", "HTML5-клиент, бэкенд и тестирование.", "code"),
    ("04", "Продюсирование", "Роадмап, релизы и работа с партнёрами.", "road"),
    ("05", "Саунд-дизайн", "Музыка, звук и озвучка наших миров.", "eq"),
]

SETTINGS = {
    "teaser_game": "boom",
    "teaser_target": "2027-04-15T12:00:00+03:00",
    "email_partners": "partners@illuminator.games",
    "email_jobs": "jobs@illuminator.games",
    "telegram": "https://t.me/illuminator_games",
    # Адрес самого сайта: по нему админка показывает превью картинок из репозитория.
    "site_url": "https://arturoplatazakazov-arch.github.io/illuminator-v3",
    # Первый экран: тексты, бегущая строка и состав слайдов.
    "hero_title": "Одна искра.",
    "hero_title_accent": "Много миров.",
    "hero_lead": (
        "Оригинальные игры на собственных механиках — Coin Collector, Jackpot Pots, "
        "Smash ’n’ Stash и другие. Сильная математика, узнаваемый арт, свой свет у каждого мира."
    ),
    "hero_eyebrow_players": "Игровая студия",
    "hero_eyebrow_ops": "Игровая студия · B2B",
    "hero_cta_players": "Смотреть игры",
    "hero_cta_players_href": "#catalog",
    "hero_cta_ops": "Запросить демо",
    "hero_cta_ops_href": "#contact",
    "hero_marquee": "Coin Collector, Hold & Win in Free Spins, Jackpot Pots, Smash ’n’ Stash, The Shakedown, 10 игр",
    "hero_games": "volt, joker, savannah",
}


SHORT_DESC = {row[0]: row[-1] for row in GAMES}


def seed(db: Session) -> dict:
    """Возвращает отчёт о том, что было создано. Повторный запуск ничего не ломает."""
    report = {"admin": False, "mechanics": 0, "games": 0, "careers": 0, "settings": 0}

    if not db.scalar(select(func.count()).select_from(AdminUser)):
        db.add(
            AdminUser(
                email=settings.admin_email.lower(),
                name="Администратор",
                password_hash=hash_password(settings.admin_password),
            )
        )
        report["admin"] = True

    by_slug: dict[str, Mechanic] = {
        m.slug: m for m in db.scalars(select(Mechanic)).all()
    }
    for pos, (slug, num, name, short, kind, desc) in enumerate(MECHANICS):
        if slug in by_slug:
            continue
        m = Mechanic(slug=slug, num=num, name=name, short_name=short, kind=kind,
                     description=LONG_DESC.get(slug, desc), position=pos)
        db.add(m)
        db.flush()
        by_slug[slug] = m
        report["mechanics"] += 1

    known_games = {g.slug for g in db.scalars(select(Game)).all()}
    for pos, (slug, name, mech_slug, rtp, mx, vol, grid, release, tags, desc) in enumerate(GAMES):
        if slug in known_games:
            continue
        mech = by_slug.get(mech_slug)
        db.add(
            Game(
                slug=slug,
                name=name,
                mechanic_id=mech.id if mech else None,
                rtp=rtp,
                max_win=mx,
                volatility=vol,
                grid=grid,
                lines=LINES.get(slug, ""),
                release=release,
                tags=tags,
                description=desc,
                cover_landscape=f"assets/games/{slug}-l.jpg",
                cover_portrait=f"assets/games/{slug}-p.jpg",
                play_url=DEMOS.get(slug, ""),
                position=pos,
            )
        )
        report["games"] += 1

    # Демо и линии появились позже самих карточек: дописываем там, где пусто.
    # Заданное руками в админке не трогаем.
    for game in db.scalars(select(Game)).all():
        if not game.play_url and DEMOS.get(game.slug):
            game.play_url = DEMOS[game.slug]
            report["play_urls"] = report.get("play_urls", 0) + 1
        if not game.lines and LINES.get(game.slug):
            game.lines = LINES[game.slug]
            report["lines"] = report.get("lines", 0) + 1
        # Описание раздулось до трёх абзацев. Переписываем только то, что
        # осталось ровно прежним однострочным текстом из GAMES.
        short = SHORT_DESC.get(game.slug)
        if short and game.description.strip() == short and LONG_DESC.get(game.slug):
            game.description = LONG_DESC[game.slug]
            report["descriptions"] = report.get("descriptions", 0) + 1

    # Рисунки карточек переименованы под то, что они рисуют; старые базы правим на месте.
    legacy_fx = {"bars": "chart", "grid": "mesh", "prod": "road", "sound": "eq"}
    for role in db.scalars(select(CareerRole)).all():
        if role.fx_kind in legacy_fx:
            role.fx_kind = legacy_fx[role.fx_kind]
            report["careers_fx"] = report.get("careers_fx", 0) + 1

    if not db.scalar(select(func.count()).select_from(CareerRole)):
        for pos, (num, title, desc, fx) in enumerate(CAREERS):
            db.add(CareerRole(num=num, title=title, description=desc, fx_kind=fx, position=pos))
            report["careers"] += 1

    for key, value in SETTINGS.items():
        if db.get(SiteSetting, key) is None:
            db.add(SiteSetting(key=key, value=value))
            report["settings"] += 1

    db.commit()
    return report


# Колонки, добавленные после первого запуска: create_all их в существующую
# таблицу не допишет, а Alembic на один файл базы разводить незачем.
LATE_COLUMNS = [
    ("games", "lines", "VARCHAR(48) DEFAULT ''"),
    ("games", "video_portrait", "VARCHAR(255) DEFAULT ''"),
    ("games", "blocks", "JSON DEFAULT '[]'"),
    ("games", "promo_url", "VARCHAR(255) DEFAULT ''"),
    ("games", "docs_url", "VARCHAR(255) DEFAULT ''"),
    ("games", "certs_url", "VARCHAR(255) DEFAULT ''"),
]


def init_db(engine) -> None:
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        for table, column, decl in LATE_COLUMNS:
            have = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
            if column not in have:
                conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
