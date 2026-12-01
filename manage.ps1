# Pollinator City — нативное управление локальным запуском.
# Команды:
#   .\manage.ps1 start     — поднять API + публичный туннель, напечатать ссылку
#   .\manage.ps1 status    — статус процессов и health-чек
#   .\manage.ps1 stop      — остановить всё
#   .\manage.ps1 restart   — stop + start
#
# Примечание: ссылка Cloudflare — временная. Постоянная демо-ссылка:
#   https://adikonwest-ctrl.github.io/pollinator-city/

param(
    [Parameter(Position = 0)]
    [ValidateSet("start", "status", "stop", "restart")]
    [string]$Command = "status"
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Backend  = Join-Path $RepoRoot "backend"
$LogDir   = Join-Path $Env:TEMP "pollinator-city"
$ApiOut   = Join-Path $LogDir "api.log"
$ApiErr   = Join-Path $LogDir "api.err.log"
$TunOut   = Join-Path $LogDir "tunnel.log"
$TunErr   = Join-Path $LogDir "tunnel.err.log"
$UrlFile  = Join-Path $LogDir "public_url.txt"
$Port     = 8000

function Find-Cloudflared {
    $cmd = Get-Command cloudflared -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $known = "$Env:LOCALAPPDATA\Microsoft\WinGet\Packages\Cloudflare.cloudflared_Microsoft.Winget.Source_8wekyb3d8bbwe\cloudflared.exe"
    if (Test-Path $known) { return $known }
    $found = Get-ChildItem "$Env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter cloudflared.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { return $found.FullName }
    return $null
}

function Get-ApiPid {
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like "*uvicorn*app.main*$Port*" } |
        Select-Object -First 1 -ExpandProperty ProcessId
}

function Get-TunnelPid {
    Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like "cloudflared*" -and $_.CommandLine -like "*127.0.0.1:$Port*" } |
        Select-Object -First 1 -ExpandProperty ProcessId
}

function Stop-Api {
    $procId = Get-ApiPid
    if ($procId) { Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue; "Остановлен API (pid $procId)" }
    else { "API не запущен" }
}

function Stop-Tunnel {
    $procId = Get-TunnelPid
    if ($procId) { Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue; "Остановлен туннель (pid $procId)" }
    else { "Туннель не запущен" }
}

function Start-Api {
    if (Get-ApiPid) { "API уже работает на порту $Port"; return }
    New-Item -ItemType Directory -Force $LogDir | Out-Null
    $p = Start-Process python -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","$Port" `
        -WorkingDirectory $Backend -PassThru -WindowStyle Hidden `
        -RedirectStandardOutput $ApiOut -RedirectStandardError $ApiErr
    Start-Sleep -Seconds 3
    "API запущен (pid $($p.Id)) на http://127.0.0.1:$Port"
}

function Start-Tunnel {
    if (Get-TunnelPid) { "Туннель уже запущен"; return }
    $cf = Find-Cloudflared
    if (-not $cf) {
        Write-Warning "cloudflared не найден. Постоянная демо-ссылка: https://adikonwest-ctrl.github.io/pollinator-city/"
        return
    }
    New-Item -ItemType Directory -Force $LogDir | Out-Null
    Remove-Item $TunOut, $TunErr -ErrorAction SilentlyContinue
    $p = Start-Process $cf -ArgumentList "tunnel","--url","http://127.0.0.1:$Port","--no-autoupdate" `
        -PassThru -WindowStyle Hidden -RedirectStandardOutput $TunOut -RedirectStandardError $TunErr

    # Ждём появления публичной ссылки в логах (cloudflared пишет её в stderr).
    $url = $null
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Seconds 1
        $match = $null
        foreach ($log in @($TunErr, $TunOut)) {
            if (Test-Path $log) {
                $match = Select-String -Path $log -Pattern "https://[a-z0-9-]+\.trycloudflare\.com" -AllMatches |
                    Select-Object -First 1
                if ($match) { break }
            }
        }
        if ($match) { $url = $match.Matches[0].Value; break }
    }

    if ($url) {
        Set-Content -Path $UrlFile -Value $url -Encoding UTF8
        "Туннель запущен (pid $($p.Id))"
        "ПУБЛИЧНАЯ ССЫЛКА: $url"
    } else {
        "Туннель запущен (pid $($p.Id)), но ссылку пока не видно — смотри $TunErr"
    }
}

switch ($Command) {
    "start" {
        Start-Api
        Start-Tunnel
    }
    "stop" {
        Stop-Api
        Stop-Tunnel
    }
    "restart" {
        Stop-Api
        Stop-Tunnel
        Start-Sleep -Seconds 1
        Start-Api
        Start-Tunnel
    }
    "status" {
        $apiPid = Get-ApiPid
        $tunPid = Get-TunnelPid
        "API:      $(if ($apiPid) { "работает (pid $apiPid)" } else { "не запущен" })"
        "Туннель:  $(if ($tunPid) { "работает (pid $tunPid)" } else { "не запущен" })"
        if (Test-Path $UrlFile) { "Ссылка:   $(Get-Content $UrlFile)" }
        try {
            $h = Invoke-RestMethod "http://127.0.0.1:$Port/api/health" -TimeoutSec 5
            "Health:   $($h.status), гексов=$($h.counts.hexes), участков=$($h.counts.sites), source=$($h.source)"
        } catch {
            "Health:   API не отвечает"
        }
    }
}
