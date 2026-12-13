# Як я працюю над Helpdesk

## Definition of Done

- [ ] Кожен критерій приймання issue має відтворювану перевірку в PR.
- [ ] Для зміни API додано тест успішного запиту й тест помилки.
- [ ] Команда `make test` завершилася з кодом 0.
- [ ] Команда `make lint` завершилася з кодом 0.
- [ ] У diff немає .env, контактів та персональних даних.
- [ ] PR містить опис перевірки й заповнений рядок AI.

## Гілки

Від актуальної main створюю одну гілку на задачу. Назва складається з типу,
косої риски і короткої суті англійською через дефіс. Приклади:
`docs/passport`, `feat/update-ticket`, `feat/delete-ticket`, `feat/list-filter-and-sort`,
`refactor/pricing`, `test/boundaries-ci`, `revert/duplicate-guide`, `ci/checks`, `fix/dependencies`.
Після злиття видаляю гілку.

## Коміти

Conventional Commits: один незалежний крок, який можна відкотити окремо.
Типи: feat, fix, docs, test, refactor, style, ci, build, chore, revert.
Наприклад, `feat: allow partial ticket updates`. Початковий коміт створює GitHub.

## Pull request

Зміни до main вношу через Pull Request. Опис містить мету, зміну поведінки,
команди перевірки, AI і для задач з issue рядок Closes #номер.
Перед злиттям перевіряю diff, lint і test. Обираю Squash and merge
із заголовком за Conventional Commits, щоб зберегти лінійну історію.

## AI

Використовую Codex для підготовки коду, тестів, документації та роботи з GitHub.
В описі кожного PR зазначаю обсяг допомоги. Результати перевірок звіряю з журналами CI.
Власний захист і пояснення рішень залишаю за собою.
