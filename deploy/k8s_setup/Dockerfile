FROM python:3.11-slim as builder
WORKDIR /app

RUN apt-get update \
    && apt-get install -y \
         curl \
         build-essential \
         libffi-dev \
    && rm -rf /var/lib/apt/lists/*

RUN curl -sSL https://install.python-poetry.org | python3 -

ENV PATH=/root/.local/bin:${PATH}

RUN python -m venv ./venv

COPY pyproject.toml poetry.lock ./

RUN . /app/venv/bin/activate && poetry install --only main

FROM python:3.11-slim as prod
WORKDIR /app
COPY --from=builder /app/venv /app/venv

ENV PATH=/app/venv/bin:${PATH}

COPY . .

CMD uvicorn src.main:app --host 0.0.0.0 --port 8000