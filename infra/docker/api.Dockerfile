FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY apps/api/pyproject.toml ./apps/api/pyproject.toml
RUN pip install --no-cache-dir ./apps/api

COPY apps/api ./apps/api

EXPOSE 8000

CMD ["uvicorn", "apollo_ai_api.main:app", "--app-dir", "apps/api", "--host", "0.0.0.0", "--port", "8000"]
