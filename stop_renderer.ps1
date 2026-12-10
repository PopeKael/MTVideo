$ErrorActionPreference = 'SilentlyContinue'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$apiStopped = $false
try {
    $response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri 'http://127.0.0.1:8766/api/stop' -TimeoutSec 20
    $apiStopped = $response.StatusCode -eq 200
} catch { }
$pattern = '--renderer-app'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$pattern*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
if (-not $apiStopped) {
    wsl.exe -d Ubuntu-24.04 --user root -- bash -lc "pkill -f '[l]mv-comfyui/main.py' || true" | Out-Null
}