# Временная публичная ссылка

**URL:** https://volt-athletes-seat-poker.trycloudflare.com

Это быстрый туннель Cloudflare без аккаунта. Он живёт, пока запущены:

- API на `127.0.0.1:8000`;
- процесс `cloudflared`.

Если ноутбук уснёт, закроется терминал или пропадёт интернет — ссылка умрёт.
Для финальной сдачи используем Render, а это ссылка только для разработки и проверки с телефона.

## Проверка

```powershell
cd C:\Users\Adilet\pollinator-city\backend
python scripts\smoke_test.py https://volt-athletes-seat-poker.trycloudflare.com
```

## Перезапуск

Терминал 1:

```powershell
cd C:\Users\Adilet\pollinator-city\backend
.\run.bat
```

Терминал 2:

```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```

Новая ссылка будет в выводе `cloudflared`.

## Остановить текущие процессы

```powershell
Stop-Process -Id 36396,30560 -Force
```

PID могут измениться после перезапуска — проверяй через `Get-Process python,cloudflared`.
