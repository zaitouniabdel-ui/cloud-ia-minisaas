<#
.SYNOPSIS
    Transforme cette machine Windows en serveur CLIA (local + Wi-Fi LAN + Cloudflare Tunnel HTTPS public).
.EXAMPLE
    .\scripts\start_local_server.ps1
.EXAMPLE
    .\scripts\start_local_server.ps1 -Port 8000 -CloudflareTunnel
#>
param(
    [int]$Port = 8000,
    [switch]$CloudflareTunnel
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

function Resolve-CloudflaredPath {
    $cmd = Get-Command cloudflared -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidates = @(
        "C:\Program Files (x86)\cloudflared\cloudflared.exe",
        "C:\Program Files\cloudflared\cloudflared.exe",
        (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\cloudflared.exe")
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) { return $p }
    }
    return $null
}

$LanIp = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object {
        $_.IPAddress -notlike "127.*" -and
        $_.IPAddress -notlike "169.254.*" -and
        $_.InterfaceAlias -notlike "*vEthernet*" -and
        $_.InterfaceAlias -notlike "*VirtualBox*" -and
        $_.PrefixOrigin -in @("Dhcp", "Manual")
    } | Select-Object -First 1 -ExpandProperty IPAddress)

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  CLIA Mini-SaaS — Serveur Local, Wi-Fi & Cloudflare HTTPS" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  Local (ce PC) :" -ForegroundColor Green
Write-Host "    - Portail (/demo)  : http://127.0.0.1:$Port/demo"
Write-Host "    - Studio 3D (/3d)  : http://127.0.0.1:$Port/3d"
Write-Host "    - Data Drift       : http://127.0.0.1:$Port/drift"
if ($LanIp) {
    Write-Host "  Reseau Wi-Fi / Hotspot (etudiants & jury sur le meme Wi-Fi) :" -ForegroundColor Yellow
    Write-Host "    - Portail (/demo)  : http://${LanIp}:$Port/demo"
    Write-Host "    - Studio 3D (/3d)  : http://${LanIp}:$Port/3d"
    Write-Host "    - Data Drift       : http://${LanIp}:$Port/drift"
}
Write-Host "  Comptes equipe (mdp 1234) : zaitouniabdel@gmail.com, aissati689@gmail.com,"
Write-Host "                              afraklaabdelaziz@gmail.com, nouhaila.salami99@gmail.com"
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

if ($CloudflareTunnel) {
    $CfPath = Resolve-CloudflaredPath
    if ($CfPath) {
        Write-Host "[CLIA] Demarrage de Cloudflare Quick Tunnel -> https://<nom>.trycloudflare.com ..." -ForegroundColor Magenta
        Start-Process -NoNewWindow -FilePath $CfPath -ArgumentList "tunnel", "--url", "http://127.0.0.1:$Port"
    } else {
        Write-Warning "cloudflared introuvable. Installez-le avec : winget install --id Cloudflare.cloudflared"
    }
}

$env:PYTHONUNBUFFERED = "1"
$env:CLIA_WARMUP = "1"
python services/api-gateway/local_server.py --host 0.0.0.0 --port $Port --warmup
