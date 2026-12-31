# GitHub Actions — последовательная инструкция (Windows)

## 0. Что готово и что нужно сделать

Это отдельная миграция исходного Task Manager с GitLab CI. Приложение и его 12
тестов сохранены, добавлено 11 тестов правил CI. Виртуальная машина, GitLab
Runner, SSH-ключи для деплоя и сервер Docker не нужны.
GitHub запускает CI на стандартных облачных Linux runners (публичный репозиторий).
GitHub Pages — только документация; это не хостинг FastAPI.

## 1. Распаковать и проверить

Распакуйте новый архив в новую папку (не поверх старого репозитория GitLab).
В VS Code откройте именно папку, где лежат pyproject.toml и .github/workflows/ci.yml.
В PowerShell:

```powershell
python --version
git --version
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest --cov=app --cov-report=term
ruff check app tests scripts
uvicorn app.main:app --reload
```

Откройте http://127.0.0.1:8000/docs. Ожидается 23 passed, ~99% покрытия app,
Ruff без замечаний. Предупреждение Starlette о httpx может присутствовать.
Ctrl+C остановит uvicorn. Linux/macOS: source .venv/bin/activate.

## 2. Создать публичный репозиторий GitHub

1. https://github.com/new → Repository name: task-manager-ci
2. Visibility: Public. Не добавлять README, .gitignore или license при создании пустого репозитория.
3. Create repository. Скопируйте HTTPS URL.

В папке НОВОГО извлечённого проекта:

```powershell
git init -b master
git add .
git status
git commit -m "feat: task manager with GitHub Actions"
git remote add origin https://github.com/USERNAME/task-manager-ci.git
git push -u origin master
```

Замените USERNAME. Git Credential Manager на Windows может открыть браузер для GitHub login.
Если попросит имя/email: git config user.name "Имя"; git config user.email "email".
Если нужна HTTPS аутентификация с токеном, используйте собственный GitHub token с
минимальными правами на этот репозиторий и разрешением на workflow (не сохранять в исходниках).
Не добавляйте .venv, data, токены или .env.

Старый GitLab-проект можно оставить без изменений. Если хотите сохранить его Git-историю
вместо нового git init, переносите новые файлы в старую локальную папку, удалите только
старые .gitlab и .gitlab-ci.yml и скрипты deploy-ci.sh/deploy-vm.sh, закоммитьте изменения,
а затем добавьте второй remote `github` и push master. Не делайте force push.

## 3. Проверить GitHub настройки

- Settings → General: Default branch = master, visibility Public.
- Settings → Actions → General: разрешить GitHub Actions, в том числе
  официальные actions и SonarSource (если будете использовать Sonar).
  Workflow permissions могут оставаться read-only по умолчанию:
  конкретные jobs запрашивают необходимые минимальные права.
- Не включайте отдельный CodeQL default setup, потому что CodeQL advanced workflow уже есть.
  Security → Code scanning/Settings → Code security. Для публичного проекта CodeQL должен быть доступен.
- Settings → Pages → Build and deployment → Source = GitHub Actions.
  Если Pages настроить до первого push не получается, сделайте после. Первый pipeline
  может показать advisory warning Configure Pages, при этом соберёт preview-артефакт.
- GitHub Actions → CI/CD Task Manager. Первый запуск должен появиться автоматически.
  Для публичного репозитория стандартные GitHub-hosted runners бесплатны при соблюдении
  правил и лимитов платформы. Не нужно настраивать собственный runner.

Если Actions не запустились: проверьте наличие .github/workflows/ci.yml в корне,
права Actions, default branch и вкладку Actions. При ошибке job откройте его лог.
В GitHub личные репозитории могут запросить общую безопасность аккаунта; мы не обещаем отсутствие любых проверок.

## 4. Первый полный запуск и переменные

Settings → Secrets and variables → Actions → Variables → New repository variable:
- Name: ENABLE_DEPLOY_STUB
- Value: true

Actions → CI/CD Task Manager → Run workflow (ветка master):
- force_build: true (галочка)
- force_docs: true (галочка)
- deploy_mode: stub

Ожидаются plan, quality, security, build, image_publish, матрица dev/test/prod,
notify, Docusaurus, Pages. unit_tests отсутствует на master по заданию.
Telegram job без секретов напишет, что уведомления пока не настроены, и не отправит сообщение.
Если Pages ещё не настроен, включите и повторите force_docs.
В summary workflow скачайте build-wheel, image-metadata, deploy-status-dev/test/prod,
ruff-report, bandit-report, gitleaks-report, pip-audit-report и trivy-report.
Trivy/pip-audit advisory: если нашли уязвимости, разберите отчёт; предупреждение не равно успешному скану.

GHCR: имя образа ghcr.io/username/task-manager-ci с тегом SHA-run-attempt.
Пакет может по умолчанию быть private, при необходимости откройте Packages → Package settings
→ Change visibility → Public (только ваш учебный образ). Репозиторий и Pages должны быть public.
Публикация образа использует GITHUB_TOKEN и packages:write, отдельный PAT не требуется.

## 5. Выпустить первый релиз (базовый тег)

Сначала убедитесь, что master-пайплайн прошёл. В PowerShell:

```powershell
git switch master
git pull --ff-only
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

Actions: tag pipeline, unit_tests, GHCR, matrix, release.
В Code → Releases появится v1.0.0, Markdown Release Notes, wheel и SHA256.
Сделайте скриншоты. Используйте semver и тег только на коммите master.

## 6. Pull Request, unit tests, Code Quality и правила веток

```powershell
git switch -c deploy/demo
```

В app/main.py найдите `@api.get("/health", tags=["System"])` и измените на
`@api.get("/health", tags=["System"], summary="Service readiness")`.
Затем:

```powershell
git add app/main.py
git commit -m "feat: improve health endpoint documentation"
git push -u origin deploy/demo
```

В ветке deploy/* unit tests и build запускаются автоматически, появляются три stubs.
В интерфейсе GitHub → Pull requests → New pull request:
base: master, compare: deploy/demo → Create pull request.

Дождитесь PR workflow. На вкладках Checks/Conversation будут результаты Ruff и pytest,
комментарий Code Quality — Ruff (от github-actions bot), JSON-артефакт.
Для демонстрации реального finding:
1. В app/main.py добавьте неиспользуемый `import math`.
2. git add app/main.py; git commit -m "test: demonstrate code quality violation"; git push.
3. Ruff становится красным, формирует аннотации в Checks и PR-комментарий с кодом F401.
   Сохраните скриншот. Не сливайте намеренно ошибочный код.
4. Удалите import math; git add app/main.py; git commit -m "fix: remove unused import"; git push.
5. Дождитесь зелёного CI, сохраните скриншот результата, Merge pull request.

Проверка Code Quality в личном репозитории выполнена через Ruff GitHub annotations,
JSON и обновляемый PR comment. Это не платная/организационная функция GitHub Code Quality.
Чтобы активировать альтернативный официальный анализ во внешнем сервисе, см. п. 13.
PR из fork не получает привилегированный comment job, но аннотации и JSON остаются.

## 7. Новая версия с изменениями

После слияния:

```powershell
git switch master
git pull --ff-only
git tag -a v1.0.1 -m "Release v1.0.1"
git push origin v1.0.1
```

Releases → v1.0.1: notes должны показывать коммиты после v1.0.0, образ и wheel.
На обоих тегах выполняются unit tests; на ветке master не выполняются.

## 8. Доказать rules: files и variables

Файлы: создайте отдельную ветку после merge, измените только docs/docs/intro.md,
например добавьте одну строку о запуске. Создайте PR. На PR plan должен показать
build=false, docs=true, tests=true. На первом push новой ветки история неизвестна:
CI намеренно собирает консервативно; поэтому для доказательства используйте PR
и его diff относительно master. На docs-only PR Docker и wheel пропускаются,
тесты и security продолжают работать, preview Docusaurus скачивается из artifacts.

Переменные: Settings → Secrets and variables → Actions → Variables →
ENABLE_DEPLOY_STUB=false. Run workflow на master с force_build=true, deploy_mode=stub.
Plan покажет stub=false, а stubs будут skipped. Верните true и повторите.
Можно также использовать deploy_mode=none, force_build и force_docs.

После проверки не оставляйте переменную в false, иначе заглушки не будут запускаться.
Чтобы продемонстрировать выбор только docs, запустите force_build=false, force_docs=true,
deploy_mode=none; wheel и Docker не запускаются.

## 9. Telegram Markdown

1. В Telegram откройте @BotFather → /newbot. Создайте бота и нажмите /start в его чате.
2. Получите ID локально, не вводя секрет в URL браузера или историю команд:

```powershell
python -c "import getpass,json,urllib.request; t=getpass.getpass('Bot token: '); d=json.load(urllib.request.urlopen('https://api.telegram.org/bot'+t+'/getUpdates')); print([u['message']['chat']['id'] for u in d['result'] if 'message' in u])"
```

3. GitHub → Settings → Secrets and variables → Actions → Secrets → New repository secret.
   TELEGRAM_BOT_TOKEN — токен; TELEGRAM_CHAT_ID — число ID (строка).
   Не вставляйте секреты в код, отчёт или переписку.
4. Actions → Run workflow master, force_build=true, deploy_mode=stub.
   notify отправит MarkdownV2 при успехе/ошибке обязательной сборки.
   На feature/PR не отправляется (защита secrets).
5. Скриншот реального сообщения со статусом, SHA-версией и URL workflow.
   Если секреты не заданы, сообщение пропускается; это не считается подтверждением.

## 10. SAST, Secret Detection и bonus

В Actions inspect Security/CodeQL, Bandit, Gitleaks, Dependency Audit.
Security → Code scanning — CodeQL findings (если отсутствуют, сохраните результат run).
Gitleaks проверяет историю git и сохраняет redacted JSON. Не коммитьте настоящие ключи.
Bandit блокирует medium severity/confidence и выше. pip-audit и Trivy advisory, JSON.
Settings → Code security → Dependabot alerts/security updates можно включить,
если доступно. .github/dependabot.yml уже настроен на pip/npm/actions/docker weekly.
Повторно используемые workflows, composite action, SHA256, smoke test, покрытие и
Dependabot — дополнительные аргументы для бонусных баллов. Бонусы не гарантированы.

## 11. Scheduled pipeline

В .github/workflows/ci.yml уже задан schedule:
`0 22 * * 0` UTC = понедельник 03:00 Asia/Yekaterinburg.
GitHub запускает schedule с default branch. План не запускает сборку/деплой/Pages.
Не нужен сервер или отдельное расписание в UI.
Чтобы дождаться подтверждения быстро, временно измените cron (например, на
`17,47 * * * *`), через коммит в master и дождитесь фактического run
с event schedule в Actions. GitHub может задержать плановые запуски.
После доказательства верните исходный cron. Не запускайте слишком часто.
Ручной Run workflow с force_build=false и force_docs=false, deploy_mode=none покажет
аналогичный результат, но не является фактическим событием schedule.
В отчёт: YAML и скриншот фактического scheduled run.

## 12. Docusaurus и Pages

Settings → Pages → Source: GitHub Actions.
Actions → Run workflow (master, force_docs=true, force_build=false, deploy_mode=none).
docs_build и publish_pages публикуют статический сайт.
Settings → Pages показывает URL, обычно https://USERNAME.github.io/task-manager-ci/.
Откройте в инкогнито, проверьте главную, API и CI/CD.
Сохраните URL/скриншот. Если configure-pages пропущен/ошибка, проверьте Source и
права Actions, затем повторите. Для github-pages environment разрешите deployment с master.

## 13. Дополнительный SonarQube Cloud (по желанию, для бонусов)

https://sonarcloud.io/ (SonarQube Cloud): войдите через GitHub и настройте
бесплатный OSS/public проект, если это доступно вашей учётной записи.
Импортируйте публичный task-manager-ci, выберите CI-based analysis (не Automatic Analysis,
чтобы не конфликтовало с CI). Скопируйте project key и organization key.
В GitHub Settings → Secrets and variables → Actions:
- Variables: SONAR_PROJECT_KEY, SONAR_ORGANIZATION;
- Secrets: SONAR_TOKEN (токен с правом анализа).

Job sonar теперь выполняет анализ master/PR из того же репозитория после quality.
На master unit-тесты не запускаются, поэтому coverage XML передаётся только в PR.
В SonarQube Cloud откройте Quality Gate и PR analysis. По возможности покажите
комментарий/quality check в PR. Это необязательная интеграция; job advisory,
при отсутствии переменных skipped. Не платите за неё, если бесплатный тариф не подходит.
Если сервис требует дополнительной регистрации или разрешений, не обходите ограничения.
Для личного репозитория native GitHub Code Quality не включается, используем
проверки Ruff + PR comment и, при желании, внешний Sonar.

## 14. Сдать отчёт

Заполните REPORT_TEMPLATE.md: ссылки на публичный repo, Pages, releases, Actions,
PR, реальные скриншоты. Покажите отсутствие unit_tests на master и наличие на feature,
matrix dev/test/prod, SHA256, результаты security, schedule, Telegram, версию.
Не заявляйте настоящий deployment: статус SIMULATED.
47 баллов по основным пунктам без VM при полной оценке, + до 10 субъективных бонусов.
57 — теоретический максимум. Оценка 5 начинается с 50.

Официальные источники:
- https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-code-scanning
- https://docs.github.com/en/code-security/how-tos/maintain-quality-code/enable-code-quality
