# Журнал рев'ю

## ЛР3

На час перевірки в репозиторії курсу немає таблиці ротації, тому для обох розборів використано запасні PR.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3 — зріз завершується на limit замість offset + limit. Друга сторінка з offset=2 і limit=2 виходить порожньою.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4 — PATCH для відсутнього номера створює запис. Потрібно перервати обробку з 404 до запису в сховище.
