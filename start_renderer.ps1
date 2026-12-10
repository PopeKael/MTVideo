$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Start-Process -FilePath 'py.exe' -ArgumentList '-3', 'app.py', '--renderer-app' -WorkingDirectory $project -WindowStyle Hidden
Start-Sleep -Milliseconds 800
Start-Process 'http://127.0.0.1:8766'
