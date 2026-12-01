# Деплой — состояние и ссылки

## Постоянная ссылка (готова ✅)

**https://adikonwest-ctrl.github.io/pollinator-city/**

Статичная демо-версия, раздаётся на GitHub Pages. Не зависит от ноутбука, не
засыпает, не требует карты и не меняется. Это ссылка для жюри.

- Источник: папка `site/` в репозитории.
- Данные генерирует `backend/scripts/export_static.py` (те же mock-данные, что и API).
- Пересборка: запушить изменения в `main` и обновить ветку `gh-pages`.

## API (FastAPI) — локально и через туннель

- Локально: `http://127.0.0.1:8000`, Swagger `/docs`.
- Публичный туннель Cloudflare: временная ссылка, живёт пока запущен `cloudflared`.

### Нативное управление

```powershell
.\manage.ps1 start     # поднять API + туннель, напечатать ссылку
.\manage.ps1 status    # процессы + health-чек
.\manage.ps1 stop      # остановить
.\manage.ps1 restart   # перезапуск
```

## GitHub (public)

https://github.com/adikonwest-ctrl/pollinator-city

## Почему не Render/Koyeb

Render требует платёжную карту (даже для free-плана), Koyeb — подтверждение
email. GitHub Pages даёт постоянную ссылку без карты и без почты, поэтому
демо размещено там. FastAPI остаётся в репозитории как основная архитектура
и работает локально + через туннель.
