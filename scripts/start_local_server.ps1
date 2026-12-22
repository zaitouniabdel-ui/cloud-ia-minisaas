<#
.SYNOPSIS
    Transforme cette machine Windows en serveur CLIA (local + Wi-Fi LAN + tunnel HTTPS public optionnel).
.EXAMPLE
    .\scripts\start_local_server.ps1
.EXAMPLE
    .\scripts\start_local_server.ps1 -Port 8000 -PublicTunnel
#>
param(
    [int]$Port = 8000,
    [switch]$PublicTunnel
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

$LanIp = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object {
        $_.IPAddress -notlike "127.*" -and
        $_.IPAddress -notlike "169.254.*" -and
        $_.InterfaceAlias -notlike "*vEthernet*" -and
        $_.InterfaceAlias -notlike "*VirtualBox*" -and
        $_.PrefixOrigin -in @("Dhcp", "Manual")
    } | Select-Object -First 1 -ExpandProperty IPAddress)

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  CLIA Mini-SaaS — Serveur Local & Reseau (0.0.0.0:$Port)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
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
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

if ($PublicTunnel) {
    $Cloudflared = Get-Command cloudflared -ErrorAction SilentlyContinue
    if ($Cloudflared) {
        Write-Host "[CLIA] Demarrage du tunnel HTTPS public via Cloudflare Quick Tunnel..." -ForegroundColor Magenta
        Start-Process -NoNewWindow -FilePath $Cloudflared.Source -ArgumentList "tunnel", "--url", "http://127.0.0.1:$Port"
    } else {
        $Ssh = Get-Command ssh -ErrorAction SilentlyContinue
        if ($Ssh) {
            Write-Host "[CLIA] Demarrage du tunnel HTTPS public via OpenSSH (localhost.run)..." -ForegroundColor Magenta
            Start-Process -NoNewWindow -FilePath $Ssh.Source -ArgumentList "-o", "StrictHostKeyChecking=accept-new", "-o", "ServerAliveInterval=30", "-R", "80:127.0.0.1:$Port", "nokey@localhost.run"
        } else {
            Write-Warning "Aucun outil de tunnel (cloudflared ou ssh) detecte. Le serveur reste accessible en local et sur le LAN."
        }
    }
}

$env:PYTHONUNBUFFERED = "1"
$env:CLIA_WARMUP = "1"
python services/api-gateway/local_server.py --host 0.0.0.0 --port $Port --warmup
