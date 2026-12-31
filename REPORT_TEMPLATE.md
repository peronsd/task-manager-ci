# Отчёт по CI/CD — GitHub Actions

**ФИО, группа:** [указать]
**Репозиторий (public):** [ссылка]
**GitHub Pages:** [ссылка]
**Release v1.0.0 / v1.0.1:** [ссылки]
**Actions master / PR / tag / schedule:** [ссылки]
**Pull Request:** [ссылка]

> Заполнять после реальных запусков. Не заявлять выполнение непроверенных интеграций.

## Проект

Task Manager REST API: FastAPI, SQLite, Docker. Стандартные GitHub-hosted runners.
Деплой-заглушка dev/test/prod из wheel-артефакта. Настоящий сервер отсутствует.
GitHub Pages публикует только документацию Docusaurus.

## Соответствие критериям

| Пункт | Реализация | Подтверждение |
|---|---|---|
| 1.1 | build.yml, container.yml | wheel / Docker build |
| 1.2 | upload/download artifact, SHA256, image.env | артефакты и скачивание |
| 1.3 | steps, jobs, needs | граф Actions |
| 1.4 | GITHUB_SHA, GITHUB_REF_NAME, vars, secrets | конфигурация, имена secrets без значений |
| 2.1 | deploy-stub.yml, dev/test/prod, SIMULATED | 3 matrix jobs и deploy-status |
| 2.2 | Не реализовано | VM не используется |
| 3.1 | Telegram MarkdownV2 | реальное сообщение с URL |
| 3.2 | build.env, /version (smoke test), deploy-status, Release | версия/статус |
| 4.1 | Composite Python setup и reusable workflows | action.yml, uses |
| 4.2 | ci.yml + quality/security/build/container/deploy-stub/release | файлы workflows |
| 4.4 | strategy.matrix | матрица dev/test/prod |
| 5.1 | Ruff | lint logs |
| 5.2 | Pytest, JUnit, Cobertura, coverage threshold 80%; master исключён | branch/PR Actions + master skipped |
| 5.3 | Ruff GitHub annotations, JSON + auto PR comment; optional Sonar | PR Checks/Conversation, finding и fix |
| 6.1 | CodeQL + Bandit | Code scanning/лог и JSON |
| 6.2 | Gitleaks --redact=100 | redacted JSON и job |
| 7.1 | master, deploy/*, semver tag | разные pipeline graphs |
| 7.2 | plan.py, git diff (PR base/head) | docs-only PR |
| 7.3 | force_build, force_docs, deploy_mode, ENABLE_DEPLOY_STUB | manual run + skipped/enabled |
| 7.4 | schedule cron | YAML и настоящий scheduled workflow run |
| 8.1 | semver tags, notes by commit history | v1.0.0, v1.0.1, release notes |
| 8.2 | gh release create/edit; wheel attached | GitHub Releases |
| 8.3–8.4 | Docusaurus → GitHub Pages | Pages URL |
| 9.1 | Trivy, pip-audit, Dependabot, Coverage, optional Sonar, SHA256, smoke test | фактические результаты |
| 9.2 | структура, документация, тесты логики plan | код, скриншоты |

## Результаты

- Pytest: [passed/coverage]; Ruff findings: [число].
- CodeQL / Bandit / Gitleaks: [результаты].
- Advisory tools pip-audit / Trivy: [фактические результаты и действия].
- Matrix: [dev/test/prod SIMULATED, версии и artifacts].
- Telegram: [статус доставки].
- Pages: [URL].
- Schedule: [cron/UTC, дата реального запуска].
- Optional SonarQube Cloud: [если подключён].
- Dependabot: [ссылка на созданный PR или конфиг; конфиг не доказывает обновление].

## Вывод

[Что проделано, замечания, исправления, ограничения.]
47 баллов основных пунктов без 2.2 при полном выполнении, плюс субъективные бонусы до 10.
