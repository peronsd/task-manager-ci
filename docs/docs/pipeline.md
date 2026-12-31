---
title: CI/CD и релизы
sidebar_position: 3
---

## Этапы

1. **plan** — выбор задач по событиям, веткам, изменённым файлам и переменным.
2. **quality** — Ruff с аннотациями, JSON и комментарием Code Quality в PR; Pytest, JUnit, Cobertura (кроме master).
3. **security** — CodeQL, Bandit, Gitleaks, дополнительный pip-audit.
4. **build** — wheel, SHA256, версия.
5. **image** — Docker build из wheel, smoke-test и Trivy. На master/semver-тегах — push в GitHub Container Registry (GHCR).
6. **deploy_stub** — matrix-заглушки dev/test/prod; каждый контур проверяет SHA256 и формирует отдельный артефакт.
7. **notify** — Telegram MarkdownV2 об успехе или ошибке защищённой сборки (master/semver).
8. **release** — Release Notes по коммитам и GitHub Release с wheel.
9. **docs** — сборка и публикация Docusaurus на GitHub Pages.

Повторно используемые workflows подключаются через `uses`, общий Python setup — composite action.
Зависимости задаются через `needs`.

## Правила

- Все ветки кроме master: unit-тесты; при PR результаты также отображаются в Checks.
- master и deploy/*: симуляции после сборки при релевантных изменениях.
- Теги vX.Y.Z: release; тег должен указывать на коммит из master.
- Документация: сборка при изменениях docs, публикация только с master.
- Scheduled run: регулярная проверка безопасности без сборки и деплоя.
- force_build / force_docs: принудительная сборка из Actions → Run workflow.
- deploy_mode=stub: принудительный запуск матрицы; deploy_mode=none — без матрицы.
- ENABLE_DEPLOY_STUB=false: отключение simulation через repository variable.

## Контуры

| Контур | Артефакт |
| --- | --- |
| dev | deploy-status-dev |
| test | deploy-status-test |
| prod | deploy-status-prod |

У каждого контура статус SIMULATED, версия и commit SHA.
Настоящий деплой не выполняется, виртуальная машина не требуется.
Smoke test запускает временный контейнер только внутри облачного runner.

## Дополнительные интеграции

Coverage, проверка SHA256, pip-audit, Trivy и Dependabot. При отдельной настройке —
SonarQube Cloud для внешнего анализа качества.
