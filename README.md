# Helpdesk кафедри

[![CI](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/actions/workflows/ci.yml)

Студент створює заявку про проблему з навчальним сервісом і отримує її номер.
Черговий бачить список звернень, а за номером відкриває конкретний опис.
Статуси `new`, `in_progress` і `done` означають нову заявку, роботу над нею та завершення.
Це навчальний API без авторизації. Використовуйте вигадані дані, адже сховище спільне
й очищається після перезапуску.

## Запуск з релізу

Потрібен Docker для Linux-контейнерів (amd64) і вільний порт 8000.

```bash
docker run --rm -p 8000:8000 ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.0
```

Відкрийте [стан сервісу](http://127.0.0.1:8000/health). Очікувані значення — `status=ok` і `version=0.1.0`.
Для зупинки натисніть Ctrl+C.

## Запуск з коду

Потрібні Git, Python 3.12+ з venv і GNU Make у Linux, WSL або Codespaces.
У Codespaces відкрийте термінал і виконайте тільки останню команду.

```bash
git clone https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk.git
cd engineering-culture-2026-fesiuk
APP_ENV=local make run
```

У другому терміналі перевірте стан сервісу і створіть заявку.

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/items -H 'Content-Type: application/json' -d '{"title":"Не відкривається розклад"}'
curl http://127.0.0.1:8000/items
```

У відповіді на POST знайдіть `id`. Відкрийте [Swagger UI](http://127.0.0.1:8000/docs)
і підставте цей номер у `GET /items/{item_id}`. Для зупинки натисніть Ctrl+C.

## Тести та перевірка коду

```bash
make test
make lint
```

Make створює локальне середовище при першому запуску. Для повторного запуску
після зміни залежностей виконайте `.venv/bin/pip install -e ".[dev]"`.

## Змінні оточення

За потреби скопіюйте `.env.example` у `.env`. Починаючи з v0.1.1, укажіть `APP_ENV=local` у `.env` або передайте значення під час запуску.

| Змінна | Типове значення | Призначення |
| --- | --- | --- |
| APP_NAME | Starter Service | Назва у Swagger UI |
| APP_ENV | обов’язкова з v0.1.1 | Назва середовища в повідомленні запуску |
| APP_HOST | 127.0.0.1 | Адреса сервера |
| APP_PORT | 8000 | Порт для HTTP |
| APP_LOG_LEVEL | info | Рівень повідомлень Uvicorn |
| APP_RELOAD | 0 | Перезапуск після змін коду. Команда `make run` вмикає його примусово |
| INTERNAL_API_KEY | порожнє | Ключ внутрішньої розсилки для запуску з коду |

## Зведення в локальній версії

Передайте `INTERNAL_API_KEY` через оточення сервера, а клієнту надайте той самий ключ через заголовок `X-Internal-Key` у запиті `GET /summary`. Без налаштування сервера зведення вимкнено (503). Відсутній або неправильний заголовок повертає 401. Ця функція ще не входить до образів v0.1.0 і v0.1.1.

## Робота з чергою

Поле `description` при створенні та редагуванні заявки приймає до 2000 символів.

`GET /items?status=new&sort=-created_at` показує спочатку найновіші відкриті заявки зі статусом new.
Щоб залишити старіші зверху, пропустіть sort. Невідомі значення дають 422.
Для `PATCH /items/{item_id}` надішліть, наприклад, `{"status":"done"}`.
Решта полів збережеться. `DELETE /items/{item_id}` видаляє заявку без відновлення
і повертає 204. Якщо номера вже немає, обидві операції повернуть 404.
