# Локальная техническая проверка миграции

Приложение app и 12 исходных тестов сохранены без изменения байтов относительно исходного проекта GitLab.
Добавлено 11 тестов логики CI (проверки веток, path filters, schedule, manual flags и release tag).
Проверялось Python 3.12.16 и Node 24 (CI: Python 3.12, Node 22).

| Проверка | Результат |
|---|---|
| Pytest | 23 passed (12 исходных + 11 планирования) |
| Coverage app | 99,15%; порог 80% |
| Ruff app/tests/scripts | All checks passed |
| Bandit medium severity/confidence и выше | 0 findings |
| Package wheel | Build successful |
| actionlint v1.7.7 | 7 workflow YAML проверены, ошибок нет |
| Bash syntax | bash -n всех shell scripts и run blocks прошёл |
| Reusable Actions versions | Все 12 action.yml по указанным тегам доступны (HTTP 200) |
| Docusaurus 3.10.2 | npm ci + production build успешно; 3 страницы; проверен project base path |
| Release notes | Локальный тест двух тегов; выбран только новый commit |

Ограничения: GitHub Actions не были запущены в реальном репозитории пользователя.
Docker в локальной среде отсутствует, поэтому сборка контейнера, smoke test, GHCR,
CodeQL, Gitleaks и Trivy должны быть подтверждены в Actions, как и pip-audit,
Telegram, GitHub Release, schedule, Pages и опциональный SonarQube Cloud.
Локальные тесты и статическая проверка YAML не заменяют реальный запуск.
Starlette предупредил о будущем переходе HTTP test client на httpx2, тесты прошли.
Python зависимости ограничены диапазонами, npm зафиксированы package-lock.json.
В PR Code Quality реализована интеграция Ruff (а не организационный продукт GitHub
Code Quality); SonarQube Cloud подключается отдельными переменными по желанию.
