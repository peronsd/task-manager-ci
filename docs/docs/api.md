---
title: REST API
sidebar_position: 2
---

| Метод | Путь | Результат |
| --- | --- | --- |
| GET | /health | Проверка состояния |
| GET | /version | Версия образа и окружение |
| GET | /tasks | Список задач |
| POST | /tasks | Новая задача |
| GET | /tasks/1 | Получение задачи |
| PATCH | /tasks/1 | Изменение задачи |
| DELETE | /tasks/1 | Удаление задачи |

## Пример

```bash
curl -X POST http://localhost:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Настроить GitHub Actions"}'

curl -X PATCH http://localhost:8000/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"completed":true}'
```

Успешное создание возвращает 201, удаление — 204, неизвестный ID — 404,
некорректные данные — 422.

Это учебный сервис без авторизации. Не подключайте к нему персональные данные
и не публикуйте его напрямую в открытый Интернет.
