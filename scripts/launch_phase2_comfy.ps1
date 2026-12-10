param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$LogName = 'phase2',
    [switch]$LowVram,
    [switch]$CacheNone,
    [switch]$DisablePinnedMemory,
    [switch]$EnableMIOpen
)

$ErrorActionPreference = 'Stop'

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $projectRoot 'runtime\py312-rocm102\Scripts\python.exe'
$comfyRoot = Join-Path $projectRoot 'runtime\ComfyUI'
$modelPaths = Join-Path $projectRoot 'runtime\config\phase2_model_paths.yaml'
$inputDir = Join-Path $comfyRoot 'input'
$outputDir = Join-Path $projectRoot 'output\phase2'
$logDir = Join-Path (Join-Path $projectRoot 'logs') $LogName

if (-not (Test-Path -LiteralPath $python)) { throw "Pinned project Python is missing: $python" }
if (-not (Test-Path -LiteralPath (Join-Path $comfyRoot 'main.py'))) { throw "Pinned ComfyUI checkout is missing: $comfyRoot" }
if (-not (Test-Path -LiteralPath $modelPaths)) { throw "Phase 2 model path map is missing: $modelPaths" }
if (Get-NetTCPConnection -State Listen -LocalPort 8188 -ErrorAction SilentlyContinue) {
    throw 'Port 8188 is already listening. Stop here and identify its owner before starting this test server.'
}

New-Item -ItemType Directory -Force -Path $inputDir, $outputDir, $logDir, (Join-Path $projectRoot 'runtime\temp') | Out-Null
$env:TEMP = Join-Path $projectRoot 'runtime\temp'
$env:TMP = $env:TEMP

$stdout = Join-Path $logDir 'comfyui.stdout.log'
$stderr = Join-Path $logDir 'comfyui.stderr.log'
$args = @(
    'main.py', '--listen', '127.0.0.1', '--port', '8188', '--disable-auto-launch',
    '--input-directory', $inputDir,
    '--output-directory', $outputDir,
    '--extra-model-paths-config', $modelPaths
)
if ($LowVram) { $args += '--lowvram' }
if ($CacheNone) { $args += '--cache-none' }
if ($DisablePinnedMemory) { $args += '--disable-pinned-memory' }
$priorMiopen = $env:COMFYUI_ENABLE_MIOPEN
if ($EnableMIOpen) { $env:COMFYUI_ENABLE_MIOPEN = '1' }
try {
    $server = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $comfyRoot `
        -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
} finally {
    if ($EnableMIOpen) {
        if ($null -eq $priorMiopen) { Remove-Item Env:COMFYUI_ENABLE_MIOPEN -ErrorAction SilentlyContinue }
        else { $env:COMFYUI_ENABLE_MIOPEN = $priorMiopen }
    }
}
$listener = $null
for ($attempt = 0; $attempt -lt 60 -and -not $listener; $attempt++) {
    Start-Sleep -Seconds 1
    $listener = Get-NetTCPConnection -State Listen -LocalPort 8188 -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($server.HasExited) { throw "ComfyUI exited during startup. Inspect $stderr and $stdout." }
}
if (-not $listener) { throw "ComfyUI did not bind to localhost:8188 within 60 seconds. Inspect $stderr and $stdout." }
Set-Content -LiteralPath (Join-Path $logDir 'server.pid') -Value $listener.OwningProcess
Write-Output "Started pinned ComfyUI PID $($listener.OwningProcess) on 127.0.0.1:8188. Logs: $logDir"
