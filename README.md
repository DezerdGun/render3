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

## Render: deploy в один сервис

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/DezerdGun/render3)

Кнопка создаёт Blueprint из `render.yaml`: Nuxt собирается в статические файлы,
FastAPI отдаёт frontend и `/api/*` на одном HTTPS-домене. Адрес API и CORS вручную
настраивать не нужно. При первом запуске дождитесь успешного health check.

Можно вручную выбрать **New → Web Service**, репозиторий `DezerdGun/render3`,
ветку `main`, runtime **Docker**, Root Directory оставить пустым,
Dockerfile Path `./Dockerfile`, Health Check `/api/health`.

**Free подходит для демонстрации:** SQLite на временном диске, записи теряются
при redeploy/restart; сервис может засыпать. Для сохранения данных выберите
платный Web Service и добавьте Persistent Disk с mount path `/data`.
`XARAJAT_DB` уже указывает на `/data/xarajat.db`. Диск подключайте до ввода
реальных данных. Это общая демонстрационная база без аккаунтов и авторизации.

### Если нужен именно New Static Site

Static Site размещает только frontend. Сначала отдельно запустите `api/` как
Web Service и получите его публичный HTTPS URL.

| Поле | Значение |
|---|---|
| Branch | `main` |
| Root Directory | `web` |
| Build Command | `npm ci && npm run generate` |
| Publish Directory | `.output/public` |
| Environment: `NODE_VERSION` | `22` |
| Environment: `NUXT_STATIC` | `true` |
| Environment: `NUXT_PUBLIC_API_BASE` | HTTPS URL вашего API, например `https://YOUR-API.onrender.com` |

В API задайте `CORS_ORIGINS` равным HTTPS URL вашего Static Site. После смены
`NUXT_PUBLIC_API_BASE` пересоберите Static Site: значение встраивается при сборке.
Если API не настроен, frontend сам по себе не сможет сохранять расходы.

Документация: [Render Blueprints](https://render.com/docs/infrastructure-as-code),
[Persistent Disks](https://render.com/docs/disks).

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
