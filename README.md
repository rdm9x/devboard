<p align="center">
  <img src="docs/cover.png" alt="devboard — ИИ-отдел разработки на твоей машине: канбан, 7 ролей, MCP" width="100%">
</p>

<h1 align="center">devboard</h1>

<p align="center">
  <b>ИИ-отдел разработки на твоей машине.</b><br>
  Ты ставишь задачу в канбан и принимаешь результат — тимлид раскладывает её на подзадачи,<br>
  раздаёт специалистам и зовёт тебя только туда, где нужно твоё «да».
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="MCP server" src="https://img.shields.io/badge/MCP-stdio%20server-8b5cf6">
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude%20Code-claude%20%2Dp-d97757">
  <a href="https://github.com/rdm9x/devboard/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/rdm9x/devboard/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="1071 tests" src="https://img.shields.io/badge/pytest-1071%20passed-34d399">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-3fc8e8"></a>
</p>

<p align="center">
  <a href="#быстрый-старт">Быстрый старт</a> ·
  <a href="#архитектура">Архитектура</a> ·
  <a href="#роли">Роли</a> ·
  <a href="#проект-в-цифрах">Цифры</a> ·
  <a href="#en-summary">English</a>
</p>

## Зачем

Большинство кодинг-агентов — один цикл в терминале: ты пишешь промпт, агент что-то делает,
ты читаешь простыню лога. devboard устроен как **маленькая организация**. Семь ролей —
тимлид, бэкенд, QA, архитектор, фронтенд, девопс, техписатель — работают на одной локальной
SQLite-доске. Лид делит работу, делегирует специалистам, проверяет результат и поднимает к
человеку только то, что того стоит: приёмку готового и рискованные операции (`git push`,
`ssh`, перезапуск службы) через **ворота одобрения**.

Всё состояние — в одном файле `data/tasks.db`: его читает дашборд, агенты ходят в него через
MCP-сервер, а ты можешь открыть его хоть `sqlite3` из консоли. Ничего не уезжает в облачный
таск-трекер; доска, журнал действий и право вето остаются у тебя.

> **Честно о проекте.** Это рабочий личный инструмент автора, опубликован как есть под MIT.
> Метод «человек ставит задачи и принимает результат, ИИ-роли исполняют» отработан здесь и
> перенесён в следующие системы автора.

## Как это выглядит

1. **+ Новая задача** → форма → задача падает в **ОЧЕРЕДЬ**.
2. **▶ Запустить** — тимлид берёт задачу, раскладывает её и делегирует; живой лог работы
   льётся в нижнюю панель.
3. Задача дошла до **НА ПРИЁМКЕ** — открываешь карточку и жмёшь **Принять** или **Вернуть**.
4. Задача в **НУЖНО ОДОБРЕНИЕ ⚠** — агент просит разрешения на рискованную операцию: читаешь,
   что именно он хочет сделать, и решаешь — **Одобрить** или **Отклонить**.

<p align="center">
  <img src="docs/screenshots/01-kanban.png" alt="Канбан: очередь, в работе, нужно одобрение, на приёмке, готово" width="49%"/>
  <img src="docs/screenshots/02-chat.png" alt="Чат с управляющим: постановка задачи и статус" width="49%"/>
</p>
<p align="center">
  <img src="docs/screenshots/03-approval-gate.png" alt="Ворота одобрения: деплой на прод ждёт решения владельца" width="49%"/>
  <img src="docs/screenshots/04-new-task.png" alt="Форма новой задачи: приоритет, исполнитель, проект, подсказка модели" width="49%"/>
</p>

## Возможности

- **Канбан с воротами** — ОЧЕРЕДЬ → В РАБОТЕ → НУЖНО ОДОБРЕНИЕ → НА ПРИЁМКЕ → ГОТОВО;
  опасное (`git push`, `ssh`, `systemctl restart`, миграции) не выполняется без явного «да»
  ([approval_gates.md](approval_gates.md)).
- **Тимлид + субагенты** — лид запускается как `claude -p` с системным промптом роли и
  MCP-сервером канбана, специалистов вызывает субагентами.
- **MCP-сервер `devboard-tasks`** — 33 инструмента: задачи, комментарии, зависимости, чат,
  проекты, артефакты, отделы, память управляющего, уведомления.
- **Живой лог** — stream-json сессии разбирается в человекочитаемые строки и уходит в
  браузер по SSE.
- **Роутер моделей** — haiku / sonnet / opus подбираются по меткам и подсказкам задач,
  без лишнего вызова LLM; можно зафиксировать модель вручную.
- **Отделы (v2.0)** — разработка, маркетинг, дизайн, продажи, поддержка, операции: у каждого
  свой канбан, роли и чат. HR-роль собирает новый отдел из YAML-шаблона в диалоге.
- **Межотдельный поток** — отделы общаются строго «лид-к-лиду», всё пишется в общий журнал.
- **Проекты и артефакты** — результаты задач лежат в `workspace/<проект>/<отдел>/<задача>/`
  и видны на карточке.
- **Чат и планёрки** — треды с управляющим, сессии планирования с лимитом раундов и бюджета.
- **Два языка** — интерфейс и вывод агентов переключаются RU / EN; режим простого языка для
  нетехнического владельца.
- **Свои роли** — новая роль = markdown-файл в [`roles/`](roles/).

## Архитектура

```mermaid
flowchart LR
    O((Владелец)) -- задачи, приёмка,<br/>одобрения --> D["Flask-дашборд<br/>канбан · чат · статистика"]
    D <-- "Python-импорт tools" --> DB[("SQLite<br/>data/tasks.db")]
    D -- "запуск сессии" --> L["Тимлид<br/>claude -p + roles/dev/lead.md"]
    L <-- "stdio MCP" --> M["MCP-сервер<br/>devboard-tasks · 33 tools"]
    M <--> DB
    L -- субагенты --> S["Бэкенд · QA · Архитектор<br/>Фронтенд · Девопс · Техписатель"]
    S -. "рискованное →<br/>NEEDS APPROVAL" .-> DB
    L -. "живой лог (SSE)" .-> D
```

- **Дашборд и агенты пишут в одну базу одним кодом:** дашборд импортирует `devboard_tasks.tools`
  напрямую, агенты зовут те же функции через MCP. Атомарность — файловая блокировка +
  `BEGIN IMMEDIATE`, проверено конкурентными писателями (`scripts/stress_test.py`).
- **MCP-сервер не демон:** это stdio-процесс, который `claude` поднимает сам по `.mcp.json`
  (его генерирует `setup.py`, шаблон — [`.mcp.json.example`](.mcp.json.example)).
- **Многоотдельный режим:**

```mermaid
graph TB
  owner((Владелец))
  hr[HR-роль<br/>создаёт отделы]
  dev[Отдел: разработка<br/>лид, бэкенд, QA, архитектор,<br/>фронтенд, девопс, техписатель]
  mkt[Отдел: маркетинг<br/>лид, копирайтер, SEO, бренд, аналитик]
  des[Отдел: дизайн]
  inter{{Межотдельный журнал<br/>только добавление}}

  owner -- создаёт --> hr
  hr -- разворачивает --> mkt
  hr -- разворачивает --> des
  owner -. владеет .-> dev
  dev -- лид-к-лиду --> mkt
  mkt -- лид-к-лиду --> des
  dev -.события.-> inter
  mkt -.события.-> inter
  des -.события.-> inter
  inter -.читает.-> owner
```

Решения задокументированы в 12 ADR — [`docs/adr/`](docs/adr/): формат ролей, отделы, HR-роль,
межотдельный поток, оптимизация токенов, слой памяти, управляющий, артефакты, треды и
планёрки, панель владельца. Подробный разбор — [ARCHITECTURE.md](ARCHITECTURE.md).

```text
dashboard/     Flask-дашборд: канбан, чат, статистика, настройки, 81 REST-эндпоинт
mcp_server/    MCP-сервер devboard-tasks: SQLite-слой, tools, роутер моделей, миграции
roles/         системные промпты ролей (markdown + YAML-frontmatter) и валидатор
templates/     YAML-шаблоны отделов для HR-роли
commands/      запуск / остановка / сессия тимлида (bash и PowerShell)
llm/           слой провайдеров по ADR-001: Claude CLI / SDK, OpenAI, Ollama, mock
vendored/      маркетинговые скиллы из anthropics/knowledge-work-plugins (Apache-2.0)
docs/adr/      архитектурные решения
```

## Роли

Каждая роль — системный промпт в [`roles/`](roles/):

| Файл | Роль | Инструменты |
|---|---|---|
| `roles/dev/lead.md` | Тимлид — планирует, раскладывает, проверяет, эскалирует | MCP `devboard-tasks`, субагенты, Read / Bash / Edit |
| `roles/бэкенд.md` | Бэкенд — пишет код и юнит-тесты | Read / Write / Edit, Bash, MCP |
| `roles/qa.md` | QA — гоняет тесты, ищет регрессии, пишет новые | Read, Bash, MCP |
| `roles/архитектор.md` | Архитектор — решения и ADR | Read, MCP |
| `roles/frontend.md` | Фронтенд | Read / Write / Edit, Bash |
| `roles/devops.md` | Девопс | Read, Bash за воротами одобрения |
| `roles/техписатель.md` | Техписатель | Read / Write / Edit только по докам |

Плюс глобальные роли — `управляющий.md` (принимает задачи владельца и раздаёт отделам) и
`hr.md` (создаёт отделы), пять ролей маркетинга в `roles/marketing/` и шесть примеров в
`roles/examples/` (код-ревьюер, аналитик, дизайнер, PM, аудитор безопасности, echo).

## Проект в цифрах

Посчитано по коду этого репозитория:

| Показатель | Значение |
|---|---|
| Тестов pytest | 1 071 проходят, 4 пропускаются (нужна живая БД или Playwright) |
| — MCP-сервер / дашборд / сквозные | 302 / 525 / 244 |
| MCP-инструментов | 33 |
| REST-эндпоинтов дашборда | 81 |
| Таблиц SQLite | 14 (+ FTS-индекс памяти) |
| Промптов ролей | 20 (7 базовых + 13 дополнительных) |
| YAML-шаблонов отделов | 6 |
| ADR | 12 |
| Ключей i18n на язык | 554 (RU и EN) |
| Строк Python без тестов | ~16 400 |
| Строк тестов | ~21 600 |
| Строк JS / CSS / HTML дашборда | ~16 000 |

## Быстрый старт

Нужно: Python 3.11+, [Claude Code](https://docs.anthropic.com/en/docs/claude-code) с
выполненным входом (`claude` в `PATH` — на нём работает команда), macOS / Linux / Windows.

```bash
git clone https://github.com/rdm9x/devboard.git
cd devboard
python3 setup.py                 # uv, два venv, .mcp.json под твою машину, прогон тестов
./commands/devboard-start.sh     # дашборд на http://127.0.0.1:4999
```

Открой <http://127.0.0.1:4999>, пройди мастер первого запуска, нажми **Загрузить демо**, чтобы
увидеть доску с примером, или сразу создай свою задачу и нажми **▶ Запустить**.
Остановить — `./commands/devboard-stop.sh`.

- **Без терминала:** двойной клик по `Запустить devboard.command` (macOS) или
  `Запустить devboard.bat` (Windows) — поставит зависимости и откроет браузер.
  Подробности для Windows — [README_WINDOWS.md](README_WINDOWS.md).
- **Если `python3` старше 3.11** — запусти установщик нужной версией, например
  `python3.12 setup.py`.
- **Docker:** `cp .env.example .env && docker compose up` поднимает дашборд и канбан на
  <http://localhost:4999>, данные живут в `./data`. В образе нет CLI `claude`, поэтому сессии
  команды запускаются только при локальной установке. Развёртывание на сервер —
  [DEPLOYMENT.md](DEPLOYMENT.md).

Тесты:

```bash
./commands/devboard-test.sh                  # MCP-сервер + дашборд
dashboard/.venv/bin/python -m pytest -q      # сквозные тесты из корня репозитория
```

## Настройка

Язык, режим тимлида и модель меняются во вкладке **Настройки**. Низкоуровневое — переменные
окружения:

| Переменная | По умолчанию | Зачем |
|---|---|---|
| `DEVBOARD_DASHBOARD_PORT` | `4999` | порт дашборда |
| `DEVBOARD_DASHBOARD_HOST` | `127.0.0.1` | адрес дашборда (`0.0.0.0` в Docker) |
| `DEVBOARD_TASKS_DB` | `data/tasks.db` | где лежит SQLite-канбан |
| `DEVBOARD_TEAM_MODEL` | — | зафиксировать модель сессии: `haiku` / `sonnet` / `opus` |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | — | уведомления владельцу (MCP-tool `notify_user`) |

Шаблон со всеми переменными — [`.env.example`](.env.example).

## Что за кадром

Канбан автора с реальными задачами, чатами и памятью управляющего остаётся у него на машине:
`data/` и `workspace/` в `.gitignore`, а правило «ничего личного в отслеживаемых файлах»
записано для агентов в [CLAUDE.md](CLAUDE.md). В репозитории — только код, промпты ролей,
шаблоны отделов, ADR и синтетические фикстуры; демо-данные на скриншотах вымышленные.

---

## EN summary

devboard is a local AI dev team in a kanban. Seven role-bots — Team Lead, Backend, QA,
Architect, Frontend, DevOps, Tech Writer — share one local SQLite board and ship real code
while you watch. You write a task; the Lead (a `claude -p` session with a role prompt and
the board's MCP server) decomposes it, delegates to specialist subagents, reviews the result
and escalates to you only for acceptance and through approval gates (`git push`, `ssh`,
service restarts). The Flask dashboard and the agents share the same tool code: 33 MCP tools,
81 REST endpoints, atomic SQLite writes, a live SSE log, a token-free model router
(haiku/sonnet/opus), RU/EN UI, and a multi-department mode where an HR role spawns new
departments from YAML templates and departments talk lead-to-lead. Design decisions are in
12 ADRs; 1,071 pytest tests pass. Quick start: `python3 setup.py && ./commands/devboard-start.sh`,
then open `http://127.0.0.1:4999` (requires Python 3.11+ and a signed-in Claude Code CLI).

---

## Лицензия

[MIT](LICENSE) © 2026 rdm9x. Маркетинговые скиллы в `vendored/` — Apache-2.0,
см. [NOTICE](NOTICE).
