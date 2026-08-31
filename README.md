# Xarajat

Учёт расходов в сумах. Два независимых сервиса:

- **`web/`** — Nuxt 3: страница на Vue SFC (HTML + CSS + JS), свой CSS без фреймворков
- **`api/`** — Python + FastAPI: REST API и хранение в SQLite через stdlib `sqlite3`

```
render3/
├── docker-compose.yml
├── api/
│   ├── main.py           # эндпоинты
│   ├── models.py         # схемы и валидация (pydantic)
│   ├── db.py             # sqlite3: подключение и схема
│   ├── requirements.txt
│   └── Dockerfile
└── web/
    ├── pages/index.vue   # вся страница: форма, диаграмма, список
    ├── assets/main.css   # чистый CSS
    ├── nuxt.config.ts
    ├── package.json
    └── Dockerfile
```

## Запуск через Docker

```bash
docker compose up --build
# web → http://localhost:3000
# api → http://localhost:8000/docs
```

База лежит в именованном томе `xarajat-data`, поэтому переживает пересборку контейнеров.

## Запуск вручную

Бэкенд:

```bash
cd api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py            # http://localhost:8000
```

Фронтенд (в другом терминале):

```bash
cd web
npm install
npm run dev               # http://localhost:3000
```

Адрес API задаётся переменной `NUXT_PUBLIC_API_BASE` (по умолчанию `http://localhost:8000`).

## API

| Метод | Путь | Что делает |
|---|---|---|
| `GET`    | `/api/health`        | Статус и число записей |
| `GET`    | `/api/categories`    | Список категорий |
| `GET`    | `/api/expenses`      | Последние расходы (`?limit=`, максимум 500) |
| `POST`   | `/api/expenses`      | Добавить: `{"title": "...", "amount": 45000, "category": "transport"}` |
| `DELETE` | `/api/expenses/{id}` | Удалить, `204` или `404` |
| `GET`    | `/api/stats`         | Общая сумма и разбивка по категориям |
| `GET`    | `/docs`              | Swagger UI |

```bash
curl -X POST http://localhost:8000/api/expenses \
  -H 'Content-Type: application/json' \
  -d '{"title":"Taksi","amount":25000,"category":"transport"}'
```

## Что стоит знать

- **Суммы — целые числа.** Хранятся в сумах без копеек: `amount` типа `int`, отрицательные
  и нулевые отсекаются валидацией (`422`).
- **Неизвестная категория** молча превращается в `boshqa` — так список категорий на фронтенде
  и в базе не расходится.
- **CORS** ограничен переменной `CORS_ORIGINS` (по умолчанию `http://localhost:3000`).
  Если фронтенд поднимается на другом адресе, её нужно поменять — иначе браузер заблокирует запросы.
- **`web/.npmrc`** держит `legacy-peer-deps=true`: npm 10.x падает на peer-графе Nuxt с ошибкой
  `Cannot read properties of null (reading 'edgesOut')`. Удалять файл не стоит.
- **SQLite пишет в один файл**, параллельная запись из нескольких процессов не рассчитана.
  Для нагрузки нужен Postgres — тогда меняется только `db.py`.
