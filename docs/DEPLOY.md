# Деплой — состояние и варианты

## Что уже работает (прямо сейчас)

- **Публичная ссылка (туннель Cloudflare):** https://volt-athletes-seat-poker.trycloudflare.com
  - Карта/UI — на `/`, Swagger — на `/docs`, health — на `/api/health`.
  - Живёт, пока на ноутбуке запущены два процесса: `python` (uvicorn на порту 8000) и `cloudflared`.
- **GitHub (public):** https://github.com/adikonwest-ctrl/pollinator-city
- **Всё остальное:** 20 тестов зелёные, smoke-тест PASS.

## Почему пока нет постоянной ссылки

Все нормальные хостинги требуют одну из трёх вещей, которые может сделать только владелец аккаунта:

1. **Платёжную карту** (Render, Railway, Fly.io) — даже для бесплатного плана.
2. **Подтверждение email** (Koyeb) — 6-значный код на почту.
3. **Email + пароль** (Hugging Face больше не даёт вход через GitHub).

Ни одно из них я не могу сделать сам.

## Как получить постоянную ссылку (нужно 1 действие от тебя)

### Вариант A — Koyeb (быстрее, без карты)

Я уже дошёл до шага подтверждения email. Код отправлен на **adikon.west@gmail.com**.

1. Открой почту `adikon.west@gmail.com`, найди письмо от Koyeb с 6-значным кодом.
2. Скажи мне этот код (или введи его сам в открытой вкладке Koyeb).
3. Дальше я сам: выберу репозиторий `adikonwest-ctrl/pollinator-city`, соберу Dockerfile и запущу. Ссылка будет вида `https://*.koyeb.app`.

### Вариант B — Render (нужна карта)

1. Открой https://dashboard.render.com → **Billing** → привяжи карту.
2. Скажи мне. Дальше я сам запущу Blueprint (`render.yaml` уже в репозитории). Ссылка вида `https://*.onrender.com`.

## Если не хочешь возиться — туннель уже даёт публичную ссылку

Для подачи заявки 2 декабря ссылка уже есть. Перед демонстрацией просто проверь, что ноутбук не спит и оба процесса живы.

### Проверить

```powershell
Get-Process python,cloudflared
python scripts\smoke_test.py https://volt-athletes-seat-poker.trycloudflare.com
```

### Перезапустить (если ссылка умерла)

Терминал 1:

```powershell
cd C:\Users\Adilet\pollinator-city\backend
.\run.bat
```

Терминал 2:

```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```

Новая ссылка появится в выводе `cloudflared` (строка `https://...trycloudflare.com`). Обнови её в README и отправь Ч3.
