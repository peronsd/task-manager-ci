# Task Manager API — GitHub Actions

Небольшой учебный REST API (FastAPI, SQLite, Docker) для демонстрации CI/CD.
Вариант **без виртуальной машины**: сборка, security scans и smoke test выполняются
на GitHub-hosted runners, deployment dev/test/prod имитируется из проверенного wheel.
У каждого контура свой артефакт deploy-status.

- [Пошаговая настройка GitHub](SETUP.md)
- [Шаблон отчёта](REPORT_TEMPLATE.md)
- [Результаты локальной проверки](LOCAL_VERIFICATION.md)
- [Исходники Docusaurus](docs/docs/intro.md)

## Локальный запуск

Python 3.12+ (CI использует 3.12), Git.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'
python -m pytest --cov=app --cov-report=term
ruff check app tests scripts
uvicorn app.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs.

Дополнительно при наличии локального Docker:

```bash
python -m build --wheel --outdir dist
docker compose up --build -d
curl http://127.0.0.1:8000/version
docker compose down
```

Без Docker на локальном компьютере CI всё равно может работать на облачных runners.
Не открывайте учебный API без авторизации в интернет.

## Pipeline

```text
plan ─┬─ quality: Ruff, unit tests (all branches except master)
      └─ security: Bandit, CodeQL, Gitleaks, pip-audit
                    │
                    ├─ build (wheel + SHA256 + build version)
                    │     ├─ image_check OR image_publish (smoke test, Trivy)
                    │     │      ├─ deploy_stub matrix [dev, test, prod]
                    │     │      ├─ notify (trusted builds)
                    │     │      └─ release (vX.Y.Z tag)
                    └─ docs_build → publish_pages (master)
```

Reusable workflows: quality, security, build, container, deploy-stub, release.
Shared composite action: `.github/actions/python/action.yml`.

| Event | Rules |
|---|---|
| Push feature/*, other branches | Unit tests, lint, security. Build on app changes. |
| Push deploy/* | Same plus matrix stubs after build. |
| Push master | Lint and security, no unit tests. Docker publish and stubs on app changes. |
| Pull request | Unit tests unless source master; lint annotations and PR comment (same repo); build by path. |
| Push vX.Y.Z tag reachable from master | Build, test, publish GHCR, stubs, Release Notes and GitHub Release. |
| workflow_dispatch | force_build, force_docs, deploy_mode inputs |
| schedule | Weekly audit; no build/deploy/docs. |

Repository variable `ENABLE_DEPLOY_STUB=true` enables stubs; `false` disables them.
Secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are optional until configured;
notifications run on master/tag builds only. SonarQube Cloud is an optional additional
integration when SONAR_PROJECT_KEY, SONAR_ORGANIZATION and SONAR_TOKEN are configured.
Native GitHub Code Quality requires an organization, so personal project uses genuine
Ruff annotations and a PR comment with JSON report, and optional SonarQube Cloud.

CodeQL uses advanced setup from the workflow. Do not separately enable default setup.
Trivy and pip-audit are advisory (their findings do not block build). Report actual results.

GitHub Pages publishes static Docusaurus documentation, not the live API.
Deployment simulation is explicitly marked SIMULATED: no real server, SSH or credentials.
