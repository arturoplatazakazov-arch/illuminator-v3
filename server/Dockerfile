# Один слой на зависимости, один на код — пересборка при правке кода быстрая.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install \
      "fastapi>=0.115" "uvicorn[standard]>=0.32" "pydantic[email]>=2.9" "pydantic-settings>=2.6" \
      "sqlalchemy>=2.0.36" "python-multipart>=0.0.32" "itsdangerous>=2.2" "bcrypt>=4.2" "pillow>=11.0"

COPY app ./app
COPY admin ./admin

# База и загрузки лежат на примонтированном диске, иначе теряются при пересборке.
ENV ILLU_DATA_DIR=/data
VOLUME ["/data"]

EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
