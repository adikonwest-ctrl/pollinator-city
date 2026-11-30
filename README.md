# Pollinator City

Прототип для Abai Bol Hackathon 2026, Case 3 — Pollinator City.

Веб-платформа показывает, где в городе не хватает зелени для опылителей, что посадить, как связать зоны коридорами и какой будет эффект.

## Структура

```
pollinator-city/
  backend/          FastAPI, mock-данные, API
  frontend/         React + MapLibre (делает Ч3)
  docs/             планы и решения
```

## Backend: быстрый старт

```powershell
cd C:\Users\Adilet\pollinator-city\backend
python -m pip install -r requirements.txt
python -m pytest -q
.\run.bat
```

API: `http://127.0.0.1:8000`
Swagger: `http://127.0.0.1:8000/docs`
Health: `http://127.0.0.1:8000/api/health`

## Эндпоинты

| Метод | Путь | Что отдаёт |
|---|---|---|
| GET | `/api/health` | статус, источник данных, количество объектов |
| GET | `/api/city/almaty/meta` | центр, bbox, счётчики |
| GET | `/api/city/almaty/grid` | GeoJSON гексов с score и факторами |
| GET | `/api/city/almaty/sites` | список участков |
| GET | `/api/sites/{id}` | карточка участка |
| GET | `/api/sites/{id}/plants` | растения участка |
| GET | `/api/plants` | справочник растений, фильтры |
| GET | `/api/city/almaty/corridors` | GeoJSON коридоров |
| POST | `/api/simulate` | суммарный эффект по выбранным участкам |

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

## Статус

- Mock-сетка: 331 гекс.
- Участки: 10.
- Растения: 15.
- Коридоры: 5.
- Тесты: 13 проходят.

Подробный план Ч2: `docs/CH2_Backend_Plan.md`.
