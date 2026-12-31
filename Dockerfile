FROM python:3.12-slim
ARG APP_VERSION=1.0.0-local
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE_PATH=/data/tasks.db APP_VERSION=$APP_VERSION
WORKDIR /app
COPY dist/*.whl /tmp/wheels/
RUN pip install --no-cache-dir /tmp/wheels/*.whl \
    && rm -rf /tmp/wheels \
    && groupadd -g 10001 taskmanager \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin taskmanager \
    && mkdir -p /data \
    && touch /data/.keep \
    && chown -R 10001:10001 /data
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 CMD ["python", "-c", "import http.client; c=http.client.HTTPConnection('127.0.0.1',8000,timeout=2); c.request('GET','/health'); raise SystemExit(0 if c.getresponse().status==200 else 1)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
