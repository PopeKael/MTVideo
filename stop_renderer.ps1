$ErrorActionPreference = 'SilentlyContinue'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$pattern = '--renderer-app'
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$pattern*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
