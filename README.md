# Helpdesk кафедри

[![CI](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/actions/workflows/ci.yml)

## Призначення

Студент створює заявку про проблему з навчальним сервісом і отримує її номер.
Черговий переглядає чергу та змінює статус з `new` на `in_progress` або `done`.
Заявки доступні всім користувачам і зникають після перезапуску процесу.
Використовуйте лише вигадані дані.

## Вимоги

Виберіть один варіант запуску. Для обох потрібні вільний порт 8000 і curl для перевірки.

- **З коду** — Linux, WSL 2 або Codespaces, Bash, Git 2.x, Python 3.12+ з venv і pip, GNU Make 4.x. Перевірки CI використовують Python 3.12.
- **Готовий реліз** — Docker з підтримкою Linux-контейнерів amd64. Для першого завантаження потрібен доступ до GHCR.

## Запуск

### З коду

У новому каталозі виконайте команди нижче. У Codespaces з відкритим репозиторієм достатньо останньої команди.

```bash
git clone https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk.git
cd engineering-culture-2026-fesiuk
APP_ENV=local make run
```

Під час першого запуску Make створить `.venv` і встановить залежності. Окремий `.env` для цієї команди не потрібен. Залиште термінал відкритим.

### З релізу

```bash
docker run --rm -p 8000:8000 ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.0
```

### Перша заявка

У другому терміналі перевірте готовність сервера.

```bash
curl -fsS http://127.0.0.1:8000/health
```

Для поточного коду очікуйте `{"status":"ok","version":"0.1.1"}`, для образу v0.1.0 — `{"status":"ok","version":"0.1.0"}`.

```bash
curl -fsS -X POST http://127.0.0.1:8000/items -H 'Content-Type: application/json' -d '{"title":"Не відкривається розклад"}'
curl -fsS 'http://127.0.0.1:8000/items?status=new&sort=-created_at'
```

У відповіді на POST знайдіть `id`. У [Swagger UI](http://127.0.0.1:8000/docs) підставте його у `GET /items/{item_id}`. Для зупинки натисніть Ctrl+C у першому терміналі.

### Робота з чергою

У поточному коді поле `description` при створенні та редагуванні заявки приймає до 2000 символів.

`GET /items?status=new&sort=-created_at` показує спочатку найновіші відкриті заявки зі статусом new.
Щоб залишити старіші зверху, пропустіть sort. Невідомі значення дають 422.
Для `PATCH /items/{item_id}` надішліть, наприклад, `{"status":"done"}`.
Решта полів збережеться. `DELETE /items/{item_id}` видаляє заявку без відновлення
і повертає 204. Якщо номера вже немає, обидві операції повернуть 404.

## Конфігурація

Для постійних локальних налаштувань виконайте `cp .env.example .env` у корені клону й заповніть файл. Не додавайте `.env` до Git. Починаючи з v0.1.1, укажіть `APP_ENV=local` у `.env` або передайте значення під час запуску.

| Змінна | Типове значення | Призначення |
| --- | --- | --- |
| APP_NAME | Starter Service | Назва у Swagger UI |
| APP_ENV | обов’язкова з v0.1.1 | Назва середовища в повідомленні запуску |
| APP_HOST | 127.0.0.1 | Адреса сервера |
| APP_PORT | 8000 | Порт для HTTP |
| APP_LOG_LEVEL | info | Рівень повідомлень Uvicorn |
| APP_RELOAD | 0 | Перезапуск після змін коду. Команда `make run` вмикає його примусово |
| INTERNAL_API_KEY | порожнє | Ключ внутрішньої розсилки для запуску з коду |

### Зведення в локальній версії

Передайте `INTERNAL_API_KEY` через оточення сервера, а клієнту надайте той самий ключ через заголовок `X-Internal-Key` у запиті `GET /summary`. Без налаштування сервера зведення вимкнено (503). Відсутній або неправильний заголовок повертає 401. Ця функція ще не входить до образів v0.1.0 і v0.1.1.

## Тести

У корені клону виконайте обидві команди.

```bash
make test
make lint
```

Очікуйте `32 passed` у pytest і `All checks passed!` від Ruff. Після зміни залежностей оновіть середовище командою `.venv/bin/pip install -e ".[dev]"`.

## Документація

- [Сайт Helpdesk](https://muliywkolnik.github.io/engineering-culture-2026-fesiuk/)
- [Вихідні файли документації](docs/)
- [Запуск, діагностика й відкат](docs/runbook.md)
- [Політика безпеки](SECURITY.md)
