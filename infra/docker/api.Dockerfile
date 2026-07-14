FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY apps/api ./apps/api
RUN pip install --no-cache-dir ./apps/api

COPY infra/docker/api-entrypoint.sh /app/api-entrypoint.sh
RUN chmod +x /app/api-entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/api-entrypoint.sh"]
CMD ["uvicorn", "apollo_ai_api.main:app", "--app-dir", "apps/api", "--host", "0.0.0.0", "--port", "8000"]
