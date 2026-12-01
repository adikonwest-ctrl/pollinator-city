# Ч2 — Backend: подробный рабочий план

**Роль:** backend, API, данные, деплой, публичная ссылка.
**Дедлайн хакатона:** 02.12.2026, 23:59 (Алматы, UTC+5).
**Внутренний дедлайн:** 02.12.2026, 18:00.
**Статус на 30.11:** end-to-end MVP работает — API + встроенная карта, 20 тестов, публичная ссылка через туннель.

**GitHub:** https://github.com/adikonwest-ctrl/pollinator-city (public, pushed).
**Постоянная ссылка (GitHub Pages):** https://adikonwest-ctrl.github.io/pollinator-city/

---

## 1. Цель Ч2

Сделать так, чтобы:

1. Ч3 мог рисовать карту, карточки и план без ожидания данных.
2. Ч1 мог просто положить свои GeoJSON-файлы, и API подхватил их.
3. Ч4 мог взять цифры для слайдов из `/api/health` и `/api/simulate`.
4. К 2 декабря была публичная ссылка, которая открывается у жюри.

**Формула успеха:** `/api/health` → `status: ok`, все эндпоинты 200, ссылка публичная, тесты зелёные.

---

## 2. Что уже сделано

- [x] Структура проекта `C:\Users\Adilet\pollinator-city`.
- [x] FastAPI-приложение, CORS, GZip.
- [x] Mock-сетка: 2107 гексов, покрывает весь Алматы.
- [x] 10 участков с факторами, растениями, стоимостью и эффектом.
- [x] 15 растений, справочник `backend/data/plants.json`.
- [x] 5 коридоров.
- [x] Эндпоинты: health, meta, grid, sites, site, site plants, plants, corridors, simulate.
- [x] 20 тестов, все проходят.
- [x] `run.bat`, `Procfile`, `requirements.txt`.
- [x] `scripts/smoke_test.py`.
- [x] `scripts/validate_data.py` — проверка формата данных Ч1.
- [x] Встроенный веб-интерфейс (`backend/app/static/index.html`, Leaflet, отдаётся на `/`).
- [x] Валидация и нормализация реальных данных в `store.py` (типы, координаты, score 0..100, `bloom_months` 1..12).
- [x] Дедупликация участков в `/api/simulate`.
- [x] README.
- [x] Git-репозиторий, коммиты.
- [x] `render.yaml` для деплоя на Render.
- [x] Публичная ссылка через Cloudflare quick tunnel (см. `docs/TUNNEL.md`).
- [x] GitHub-репозиторий: https://github.com/adikonwest-ctrl/pollinator-city (public, `gh auth login` выполнен).

**Текущий источник данных:** `mixed` — растения уже из `plants.json`, остальное mock. Это нормально.

---

## 3. Как запустить

```powershell
cd C:\Users\Adilet\pollinator-city\backend
python -m pip install -r requirements.txt
python -m pytest -q
.\run.bat
```

Проверка:

```powershell
python scripts\smoke_test.py
```

Публичная проверка:

```powershell
python scripts\smoke_test.py https://your-service.onrender.com
```

Swagger: `http://127.0.0.1:8000/docs`
Health: `http://127.0.0.1:8000/api/health`

---

## 4. API-контракт

### 4.1. Сводка

| Метод | Путь | Ответ |
|---|---|---|
| GET | `/api/health` | статус, источник, счётчики, warnings |
| GET | `/api/city/almaty/meta` | центр, bbox, счётчики |
| GET | `/api/city/almaty/grid` | GeoJSON FeatureCollection гексов |
| GET | `/api/city/almaty/sites?limit=10` | список участков |
| GET | `/api/sites/{id}` | карточка участка |
| GET | `/api/sites/{id}/plants` | растения участка с share |
| GET | `/api/plants?type=дерево&month=4` | справочник растений |
| GET | `/api/city/almaty/corridors` | GeoJSON коридоров |
| POST | `/api/simulate` | суммарный эффект |

### 4.2. Health

```json
{
  "status": "ok",
  "service": "Pollinator City API",
  "version": "0.1.0",
  "city": "Алматы",
  "city_slug": "almaty",
  "source": "mixed",
  "sources": {
    "grid": "mock",
    "sites": "mock",
    "plants": "real",
    "corridors": "mock"
  },
  "counts": {
    "hexes": 2107,
    "sites": 10,
    "plants": 15,
    "corridors": 5
  },
  "warnings": []
}
```

### 4.3. Гекс

```json
{
  "type": "Feature",
  "id": "mock-+00-+00",
  "geometry": { "type": "Polygon", "coordinates": [[[76.88, 43.23]]] },
  "properties": {
    "h3": "mock-+00-+00",
    "score": 78.4,
    "area_km2": 0.2,
    "factors": {
      "green_gap": 0.82,
      "connectivity": 0.61,
      "water": 0.12,
      "vacant": 0.44,
      "people": 0.73,
      "barrier": 0.20
    }
  }
}
```

Фронтенд может пересчитывать score по своим весам, не дёргая API.

### 4.4. Участок

```json
{
  "id": "site-001",
  "name": "Пустырь у Зелёного базара",
  "district": "Алмалинский",
  "centroid": [76.955, 43.245],
  "area_m2": 12500,
  "score": 82.1,
  "factors": { "green_gap": 0.88, "barrier": 0.25 },
  "description": "Крупный пустырь рядом с рынком...",
  "plants": [
    { "id": "klever", "share": 0.25 }
  ],
  "cost_kzt": 4655000,
  "plants_count": 25040,
  "impact": {
    "trees": 40,
    "co2_kg_year": 1130.0,
    "cooling_c": 1.4,
    "pollinator_index": 0.85
  }
}
```

### 4.5. Simulate

Запрос:

```json
{ "site_ids": ["site-001", "site-002"] }
```

Ответ:

```json
{
  "site_ids": ["site-001", "site-002"],
  "area_m2": 20700.0,
  "plants_count": 41458,
  "cost_kzt": 7651000,
  "co2_kg_year": 1690.0,
  "cooling_c": 1.3,
  "pollinator_index": 0.81,
  "breakdown": [
    {
      "id": "site-001",
      "name": "Пустырь у Зелёного базара",
      "area_m2": 12500.0,
      "cost_kzt": 4655000,
      "plants_count": 25040,
      "co2_kg_year": 1130.0,
      "cooling_c": 1.4,
      "pollinator_index": 0.85
    }
  ]
}
```

### 4.6. Ошибки

```json
{ "detail": "Участок 'site-999' не найден" }
```

Коды: 404 — нет города/участка, 422 — неверный запрос.

---

## 5. Данные от Ч1

Ч1 кладёт файлы в `backend/data/`. Backend подхватывает их при старте.

### 5.1. `hexes.geojson`

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": { "type": "Polygon", "coordinates": [] },
      "properties": {
        "h3": "891f4d...",
        "score": 78.4,
        "area_km2": 0.105,
        "factors": {
          "green_gap": 0.82,
          "connectivity": 0.61,
          "water": 0.12,
          "vacant": 0.44,
          "people": 0.73,
          "barrier": 0.20
        }
      }
    }
  ]
}
```

### 5.2. `sites.json`

Список объектов из раздела 4.4. Обязательные поля: `id`, `name`, `centroid`, `area_m2`, `score`, `factors`, `plants`, `cost_kzt`, `plants_count`, `impact`.

### 5.3. `corridors.geojson`

FeatureCollection с `LineString`. В properties: `id`, `from`, `to`, `length_m`, `kind`.

### 5.4. `plants.json`

Список растений: `id`, `name`, `latin`, `type`, `bloom_months`, `water_need`, `sun`, `height_cm`, `price_kzt`, `native`, `pollinator_value`.

### 5.5. Правила

- Если файла нет — mock, warning нет.
- Если файл битый — mock + warning в `/api/health`.
- Если формат не тот — mock + warning.
- После замены данных перезапустить сервер.
- Проверить: `source` и `sources` в `/api/health`.

**Важно для деплоя:** `.gitignore` не пускает `backend/data/*.geojson` в git. Если реальные данные нужны на публичном сервере, либо `git add -f`, либо генерировать mock на старте. Для хакатона достаточно mock, но Ч1 надо предупредить.

---

## 6. Интеграция с Ч3

**Base URL локально:** `http://127.0.0.1:8000`
**CORS:** разрешены все origin, можно с `localhost:5173`.

```ts
const API = "http://127.0.0.1:8000";

const grid = await fetch(`${API}/api/city/almaty/grid`).then(r => r.json());
const sites = await fetch(`${API}/api/city/almaty/sites`).then(r => r.json());
const site = await fetch(`${API}/api/sites/site-001`).then(r => r.json());
const corridors = await fetch(`${API}/api/city/almaty/corridors`).then(r => r.json());

const totals = await fetch(`${API}/api/simulate`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ site_ids: ["site-001", "site-002"] }),
}).then(r => r.json());
```

**Что нужно Ч3 в первую очередь:**

1. `/api/city/almaty/grid` — тепловая карта.
2. `/api/city/almaty/sites` — сайдбар.
3. `/api/sites/{id}` — карточка.
4. `/api/sites/{id}/plants` — растения.
5. `/api/city/almaty/corridors` — коридоры.
6. `/api/simulate` — итоги плана.

**Договорённость:** если API падает, Ч3 показывает mock из своего файла, а не пустой экран. Но к вечеру 1 декабря API должен быть живым.

---

## 7. Деплой

### Вариант A — Render (основной)

1. Запушить репозиторий на GitHub.
2. Render → New → Web Service.
3. Подключить репозиторий.
4. Root Directory: `backend`.
5. Build Command: `pip install -r requirements.txt`.
6. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
7. Health Check Path: `/api/health`.
8. Deploy, дождаться `Live`.
9. Открыть `https://...onrender.com/api/health` и `/docs`.

**Free tier засыпает.** Перед защитой открыть health за 2–3 минуты, чтобы сервис проснулся.

### Вариант B — Railway

То же самое, Start Command из `Procfile`. Плюс — меньше засыпает.

### Вариант C — ngrok (запасной)

```powershell
ngrok http 8000
```

Ссылка живёт, пока запущен ngrok и ноутбук. Для жюри лучше Render.

### Переменные окружения

| Переменная | По умолчанию | Зачем |
|---|---|---|
| `CITY_SLUG` | `almaty` | slug в URL |
| `CITY_NAME` | `Алматы` | отображаемое имя |
| `CITY_CENTER_LAT` | `43.238949` | центр карты |
| `CITY_CENTER_LNG` | `76.889709` | центр карты |
| `POLLINATOR_DATA_DIR` | `backend/data` | путь к данным |

---

## 8. План по дням

### 30.11, вечер

- [x] Каркас FastAPI.
- [x] Mock-данные.
- [x] Все эндпоинты.
- [x] Тесты.
- [x] `plants.json`.
- [x] Smoke-тест.
- [x] Встроенная карта (временный фронт для демо).
- [x] Публичная ссылка через Cloudflare tunnel.
- [x] `smoke_test.py` по публичной ссылке — PASS.
- [x] Запушить на GitHub (`gh auth login` выполнен, репозиторий public).
- [ ] Задеплоить на Render — **нужна карта**: Render требует привязать платёжное средство даже для free-плана.
- [ ] Отправить Ч3 базовый URL.
- [ ] Проверить CORS из браузера с фронта Ч3.

### 01.12, день

- [ ] Забрать у Ч1 `hexes.geojson` и `sites.json`.
- [ ] Проверить схему, при необходимости написать адаптер.
- [ ] Перезапустить, проверить `source: real`.
- [ ] Проверить, что `/api/simulate` считает на реальных участках.
- [ ] Забрать `corridors.geojson`.
- [ ] Добавить обработку битых данных.
- [ ] Проверить скорость ответа (gzip, размер).
- [ ] Исправить баги от Ч3.
- [ ] Обновить деплой.

### 02.12, до 18:00

- [ ] Финальный деплой.
- [ ] `smoke_test.py` по публичной ссылке.
- [ ] Проверить `/docs` и все эндпоинты.
- [ ] Проверить ссылку с телефона и в инкогнито.
- [ ] Обновить README.
- [ ] Передать Ч4 ссылку на API и цифры для слайдов.
- [ ] Сделать скриншот health.
- [ ] Резервный вариант: локальный запуск + ngrok.

---

## 9. Тесты

```powershell
cd C:\Users\Adilet\pollinator-city\backend
python -m pytest -q
```

Ожидание: `20 passed`.

Smoke:

```powershell
python scripts\smoke_test.py
python scripts\smoke_test.py https://your-service.onrender.com
```

Ожидание: все `OK`, `RESULT: PASS`.

---

## 10. Definition of Done

- [ ] `/api/health` отдаёт `status: ok`.
- [ ] `/api/city/almaty/grid` отдаёт > 100 гексов.
- [ ] `/api/city/almaty/sites` отдаёт 10 участков.
- [ ] `/api/sites/site-001` отдаёт карточку.
- [ ] `/api/sites/site-001/plants` отдаёт растения.
- [ ] `/api/plants` фильтруется по типу и месяцу.
- [ ] `/api/city/almaty/corridors` отдаёт коридоры.
- [ ] `POST /api/simulate` считает итоги.
- [ ] 404 на неизвестный город и участок.
- [ ] 20 тестов проходят.
- [ ] Публичная ссылка открывается.
- [ ] CORS работает с фронтом.
- [ ] README с запуском.
- [ ] Ссылка отправлена Ч3 и Ч4.

---

## 11. Вопросы команде

**Ч1:**
- Когда будут `hexes.geojson` и `sites.json`?
- Названия полей совпадают с контрактом?
- Кто делает кластеризацию участков — Ч1 или Ч2?
- Коридоры: GeoJSON LineString?
- Какой bbox и slug города?

**Ч3:**
- Какие эндпоинты нужны первыми?
- Нужен ли `meta` для центра и bbox?
- Какой формат ошибок удобен?
- Нужны ли данные для ползунков весов?

**Ч4:**
- Какие цифры нужны для слайдов?
- Нужен ли PDF или достаточно скриншота?
- Какие подписи к эффекту использовать?

---

## 12. Риски

| Риск | Что делать |
|---|---|
| Ч1 не успевает с данными | mock уже работает, не блокируемся |
| Реальные данные другого формата | адаптер в `store.py`, не менять API |
| Render засыпает | прогреть health перед защитой |
| Большой GeoJSON | упростить геометрию, gzip уже включён |
| CORS | разрешены все origin |
| Публичная ссылка упала | ngrok + локальный запуск + видео |
| Нет времени на simulate | оставить mock-цифры, но честно подписать |

---

## 13. Что не делаем

- Авторизацию.
- Базу данных.
- WebSocket.
- ML-модель.
- PDF-отчёт (P2).
- Загрузку файлов.
- Админку.

Всё это — только слова на слайде «roadmap».
