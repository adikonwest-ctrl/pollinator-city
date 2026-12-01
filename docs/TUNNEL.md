# Публичная ссылка (туннель) — управление

> Постоянная ссылка уже есть: **https://adikonwest-ctrl.github.io/pollinator-city/**
> Туннель ниже — только для доступа к живому FastAPI `/docs`, когда это нужно.

## Управление одной командой

```powershell
cd C:\Users\Adilet\pollinator-city
.\manage.ps1 start     # API + туннель, напечатает ссылку
.\manage.ps1 status    # статус
.\manage.ps1 stop      # остановить
.\manage.ps1 restart   # перезапуск
```

Ссылка туннеля сохраняется в `%TEMP%\pollinator-city\public_url.txt`.

## Важно

- Туннель Cloudflare — временный: ссылка меняется при каждом перезапуске и
  умирает, если ноутбук уснул или пропал интернет.
- Для сдачи используй **постоянную** ссылку на GitHub Pages (см. выше).
- Локально API доступен без туннеля: `http://127.0.0.1:8000` (Swagger `/docs`).
