# Pollinator City

Прототип для Abai Bol Hackathon 2026, Case 3 — Pollinator City.

Веб-платформа показывает, где в городе не хватает зелени для опылителей, что посадить, как связать зоны коридорами и какой будет эффект.

**▶ Открыть демо (постоянная ссылка):** https://adikonwest-ctrl.github.io/pollinator-city/

## Что уже работает (MVP, end-to-end)

- Интерактивная карта Алматы с гекс-сеткой (2107 гексов), раскрашенной по приоритету.
- Рейтинг из 10 приоритетных участков с карточкой: факторы, бюджет, что посадить, эффект (деревья, CO₂, охлаждение).
- Ползунки весов — карта и рейтинг пересчитываются на лету.
- Коридоры между зонами (вкл/выкл).
- «Мой план»: добавление участков, суммарная смета и эффект, выгрузка CSV.
- Честный индикатор источника данных: mock / mixed / real.

## Структура

```
pollinator-city/
  backend/          FastAPI + встроенный фронтенд (Leaflet)
  site/             статичная демо-версия для GitHub Pages (постоянная ссылка)
  frontend/         React + MapLibre (делает Ч3) — подключается к /api
  docs/             планы и решения
```

Две точки входа:

1. **Статичная демка** (`site/`) — раздаётся на GitHub Pages, работает без
   сервера, всё считается в браузере. Это и есть постоянная публичная ссылка.
   Данные генерирует `backend/scripts/export_static.py` (те же mock-данные, что
   отдаёт API).
2. **API** (`backend/`) — FastAPI, полный контракт `/api/*` и Swagger. Встроенный
   UI на `/` (в `backend/app/static/index.html`), чтобы не блокировать Ч3.

## Backend: быстрый старт

```powershell
cd C:\Users\Adilet\pollinator-city\backend
python -m pip install -r requirements.txt
python -m pytest -q
.\run.bat
```

- Веб-интерфейс: `http://127.0.0.1:8000/`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/api/health`

## Эндпоинты

| Метод | Путь | Что отдаёт |
|---|---|---|
| GET | `/` | встроенный веб-интерфейс |
| GET | `/api/health` | статус, источник данных, количество объектов |
| GET | `/api/city/almaty/meta` | центр, bbox, счётчики |
| GET | `/api/city/almaty/grid` | GeoJSON гексов с score и факторами |
| GET | `/api/city/almaty/sites` | список участков (сортировка по score) |
| GET | `/api/sites/{id}` | карточка участка |
| GET | `/api/sites/{id}/plants` | растения участка |
| GET | `/api/plants` | справочник растений, фильтры (`type`, `month`, `native`, …) |
| GET | `/api/city/almaty/corridors` | GeoJSON коридоров |
| POST | `/api/simulate` | суммарный эффект по выбранным участкам (дедупликация) |

Пример:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/api/city/almaty/sites"
```

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/simulate" `
  -ContentType "application/json" `
  -Body '{"site_ids":["site-001","site-002"]}'
```

## Данные

Backend сам определяет, что использовать:

- `backend/data/hexes.geojson` — реальные гексы от Ч1;
- `backend/data/sites.json` — участки;
- `backend/data/corridors.geojson` — коридоры;
- `backend/data/plants.json` — справочник растений.

Если файла нет или он битый — поднимается mock и пишется warning в `/api/health`.
Источник по каждому слою виден в поле `sources`.

Перед тем как класть файлы от Ч1, проверь формат:

```powershell
python scripts\validate_data.py
```

Скрипт подскажет, какие поля неверные (score вне 0..100, centroid не `[lng, lat]`,
`bloom_months` вне 1..12 и т.д.).

## Статус

- Гекс-сетка: 2107 (весь Алматы, mock).
- Участки: 10.
- Растения: 15.
- Коридоры: 5.
- Тесты: 20 проходят.

Подробный план Ч2: `docs/CH2_Backend_Plan.md`.
Публичная ссылка и перезапуск туннеля: `docs/TUNNEL.md`.
