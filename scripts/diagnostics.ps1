param(
    [switch]$RunGpuSmoke
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $projectRoot 'runtime\py312-rocm102\Scripts\python.exe'
$reportPath = Join-Path $projectRoot 'logs\diagnostics.txt'

if (-not (Test-Path -LiteralPath $python)) { throw "Project Python environment missing: $python" }
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $reportPath),(Join-Path $projectRoot 'runtime\temp') | Out-Null
$env:TEMP = Join-Path $projectRoot 'runtime\temp'
$env:TMP = $env:TEMP

@(
    "MT Video diagnostics — $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')",
    "Python: $(& $python --version 2>&1)",
    "ComfyUI commit: $(git -C (Join-Path $projectRoot 'runtime\ComfyUI') rev-parse HEAD)",
    "Disk: $([math]::Round((Get-Volume -DriveLetter F).SizeRemaining / 1GB, 1)) GB free on F:"
) | Set-Content -LiteralPath $reportPath -Encoding utf8

& $python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'HIP: {torch.version.hip}'); print(f'GPU available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none"}')" 2>&1 |
    Tee-Object -FilePath $reportPath -Append
if ($LASTEXITCODE -ne 0) { throw "PyTorch inventory failed with code $LASTEXITCODE; see $reportPath" }

if ($RunGpuSmoke) {
    & $python (Join-Path $PSScriptRoot 'gpu_smoke.py') 2>&1 | Tee-Object -FilePath $reportPath -Append
    if ($LASTEXITCODE -ne 0) { throw "GPU tensor smoke failed with code $LASTEXITCODE; see $reportPath" }
}

& $python -m pip check 2>&1 | Tee-Object -FilePath $reportPath -Append
if ($LASTEXITCODE -ne 0) { throw "Python dependency check failed with code $LASTEXITCODE; see $reportPath" }
Write-Output "Diagnostics written to $reportPath"
