$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $projectRoot 'runtime\py312-rocm102\Scripts\python.exe'
$comfyRoot = Join-Path $projectRoot 'runtime\ComfyUI'
$runtimeTemp = Join-Path $projectRoot 'runtime\temp'

if (-not (Test-Path -LiteralPath $python)) { throw "Project Python environment missing: $python" }
if (-not (Test-Path -LiteralPath (Join-Path $comfyRoot 'main.py'))) { throw "ComfyUI checkout missing: $comfyRoot" }
New-Item -ItemType Directory -Force -Path $runtimeTemp | Out-Null
$env:TEMP = $runtimeTemp
$env:TMP = $runtimeTemp

Push-Location $comfyRoot
try {
    & $python 'main.py' --listen 127.0.0.1 --port 8188
    if ($LASTEXITCODE -ne 0) { throw "ComfyUI exited with code $LASTEXITCODE" }
}
finally {
    Pop-Location
}
