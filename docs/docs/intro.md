---
id: intro
title: Быстрый старт
slug: /
sidebar_position: 1
---

Task Manager — небольшой REST API для управления задачами на FastAPI, SQLite и Docker.
Проект демонстрирует CI/CD, тестирование, анализ качества, security scanning,
сборку артефактов и деплой в независимые окружения.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

OpenAPI/Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs).

## Docker

```bash
python -m build --wheel --outdir dist
docker compose up --build -d
curl http://localhost:8000/version
```

SQLite хранит задачи в именованном Docker volume. Контейнер запускается от непривилегированного пользователя.

Далее: [Описание API](./api.md) и [CI/CD](./pipeline.md).
