# Runbook Helpdesk

## Як запустити

На вільному порту 8000 запустіть v0.1.1. Очікуйте ідентифікатор контейнера.

```bash
docker run -d --name helpdesk -p 127.0.0.1:8000:8000 -e APP_ENV=production ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl -fsS --retry 8 --retry-delay 1 --retry-all-errors http://127.0.0.1:8000/health
```

Очікуйте HTTP 200 і `{"status":"ok","version":"0.1.1"}`.

## Де логи

```bash
docker ps -a --filter name=helpdesk
docker logs --tail 80 helpdesk
```

Після успішного старту видно `Application startup complete`. Якщо журнал містить `APP_ENV не задана`, перевірте команду запуску. Збережіть журнал перед видаленням контейнера.

## Як відкотити реліз

Завантажте попередню версію перед зупинкою.

```bash
docker pull ghcr.io/muliywkolnik/engineering-culture-2026-fesiuk:v0.1.0
```

Перезапуск очищає чергу. Після успішного завантаження зупиніть і приберіть лише контейнер цієї інструкції.

```bash
docker stop helpdesk && docker rm helpdesk
```

Далі виконайте команди з розділу «Що зробили» в [інструкції відкату](rollback.md). Перевірте `status=ok` та `version=0.1.0`.

## Логи та стан сервісу

Для версії з ЛР9 запустіть актуальний код у корені репозиторію командою
`APP_ENV=local make run > service.log 2>&1`. Образ v0.1.1 вище ще не містить метрик.
JSON-логи застосунку йдуть у stdout. У другому терміналі перевірте доступність
і [показники SLO](slo.md).

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
grep '"status": 5' service.log | tail -10
```

Код виходу 0 означає HTTP 200. За іншого результату перевірте порт і останні
рядки `service.log`. Щоб знайти запит за заголовком `X-Request-ID`, підставте
його значення замість ID у `grep -F 'ID' service.log`. Збережіть лог перед
перезапуском, бо лічильники обнуляться, а команда запуску перезапише файл.
