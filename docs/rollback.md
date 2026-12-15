# Відкат v0.1.1 на v0.1.0

## Що сталось

15 грудня 2026 року в [GitHub Actions](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/actions/runs/49593903181) перевірили запуск опублікованого образу без змін у конфігурації. Попередню версію заздалегідь завантажили на раннер. Після виходу з GHCR новий образ отримали анонімно.

```bash
docker run --rm -p 8000:8000 ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.1
```

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Через 1,534 с від запуску скрипт підтвердив причину за рядком `RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.`
У v0.1.1 перевірка в lifespan виконується при старті сервера. Тести HTTP-маршрутів без запуску lifespan цю помилку пропускають, а в CI для перевірки контейнера задано `APP_ENV=test`.

## Що зробили

Повернули попередній образ без зміни коду та перевірили і стан, і версію.

```bash
docker run --rm -d --name helpdesk -p 8000:8000 ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.0
curl -fsS --retry 10 --retry-all-errors --retry-delay 1 http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.0"}
```

Час відкату — 0,0464 хвилини (2,785 с). Це весь інтервал від спроби запуску v0.1.1 до першого успішного /health v0.1.0, включно з виявленням помилки. Перший запит отримав скидання з’єднання, наступний за секунду пройшов. Заміри автоматичні на одному раннері з кешованим образом v0.1.0. Вміст черги в пам’яті після перезапуску не відновлюється.

## Що далі

У README залишили v0.1.0 для запуску однією командою. Перевірили також v0.1.1 із явно заданим середовищем.

```bash
docker stop helpdesk
docker run --rm -d --name helpdesk -p 8000:8000 -e APP_ENV=production ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.1
curl -fsS --retry 10 --retry-all-errors --retry-delay 1 http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

Після перевірки зупиніть контейнер командою `docker stop helpdesk`.

## Що зробили б інакше

Перед публікацією перевірили б новий образ командою з попередньої інструкції, змінивши лише тег. Для обов’язкових змінних додали б окремий тест запуску без конфігурації та приклад міграції в описі релізу.
