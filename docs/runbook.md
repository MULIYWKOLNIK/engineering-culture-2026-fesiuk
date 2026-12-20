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

## Інцидент із відповідями 500 на GET /items

Навіть коли /health повертає 200, перевірте частку 5xx, час першої помилки
та клас винятку. Підставте поточний файл логів замість incident.log.

```bash
curl -fsS http://127.0.0.1:8000/metrics
grep '"status": 500' incident.log | head -3
grep -n -E 'archive.py|ZeroDivisionError' incident.log | head
```

Спершу збережіть лог і призупиніть розгортання. Якщо трасування веде до
RecentWindow.observe, відключіть імпорт і виклик window.observe у storage.py
через PR, як у [відновленні №34](https://github.com/MULIYWKOLNIK/engineering-culture-2026-fesiuk/pull/34).
Для іншої причини перевірте останню зміну за request_id перед [відкатом](rollback.md).
Перезапуск очищає чергу в пам’яті. Після перезапуску пишіть лог в інший файл.

На локальному стенді з тестовими даними перевірте щонайменше одну ротацію
вікна. Команда навантаження створює заявки.

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
python3 tools/load.py --seconds 120
```

Очікуйте код виходу 0 від healthcheck і жодної відповіді 5xx у звіті.
Див. [розбір інциденту](postmortems/2026-12-20-window.md).
