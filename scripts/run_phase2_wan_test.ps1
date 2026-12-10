param(
    [Parameter(Mandatory = $true)][int]$Width,
    [Parameter(Mandatory = $true)][int]$Height,
    [int]$Frames = 17,
    [int]$Steps = 8,
    [long]$Seed = 20261127,
    [string]$RunName = 'baseline'
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$serverUrl = 'http://127.0.0.1:8188'
$workflowPath = Join-Path $projectRoot 'workflows\phase2_wan22_ti2v5b_i2v_api.json'
$logDir = Join-Path $projectRoot 'logs\phase2'
$listener = Get-NetTCPConnection -State Listen -LocalPort 8188 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $listener) { throw 'ComfyUI is not listening on localhost:8188.' }
$comfyPid = [int]$listener.OwningProcess

if (-not (Get-NetTCPConnection -State Listen -LocalPort 8188 -ErrorAction SilentlyContinue)) {
    throw 'ComfyUI is not listening on localhost:8188.'
}
if (-not (Test-Path -LiteralPath $workflowPath)) { throw "Workflow missing: $workflowPath" }

$workflow = Get-Content -LiteralPath $workflowPath -Raw | ConvertFrom-Json
$workflow.'7'.inputs.width = $Width
$workflow.'7'.inputs.height = $Height
$workflow.'7'.inputs.length = $Frames
$workflow.'9'.inputs.steps = $Steps
$workflow.'9'.inputs.seed = $Seed
$workflow.'12'.inputs.filename_prefix = "phase2/$RunName`_wan22_${Width}x${Height}_f${Frames}_s${Steps}_seed${Seed}"
$workflowBytes = [System.Text.Encoding]::UTF8.GetBytes(($workflow | ConvertTo-Json -Depth 50 -Compress))
$payload = [System.Text.Encoding]::UTF8.GetString($workflowBytes)

if (-not ('Phase2MemoryStatus' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class Phase2MemoryStatus {
    [StructLayout(LayoutKind.Sequential)]
    public struct MEMORYSTATUSEX {
        public uint dwLength;
        public uint dwMemoryLoad;
        public ulong ullTotalPhys;
        public ulong ullAvailPhys;
        public ulong ullTotalPageFile;
        public ulong ullAvailPageFile;
        public ulong ullTotalVirtual;
        public ulong ullAvailVirtual;
        public ulong ullAvailExtendedVirtual;
    }
    [DllImport("kernel32.dll", SetLastError=true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX lpBuffer);
}
'@
}

$stats = Invoke-RestMethod -Uri "$serverUrl/system_stats" -TimeoutSec 10
$device = $stats.devices | Where-Object { $_.type -eq 'cuda' } | Select-Object -First 1
$memoryStatus = New-Object Phase2MemoryStatus+MEMORYSTATUSEX
$memoryStatus.dwLength = [Runtime.InteropServices.Marshal]::SizeOf($memoryStatus)
[void][Phase2MemoryStatus]::GlobalMemoryStatusEx([ref]$memoryStatus)
if ($memoryStatus.ullAvailPhys -lt 16GB) {
    throw "Wan 2.2 baseline requires at least 16 GiB available physical RAM for a safe attempt; found $([math]::Round($memoryStatus.ullAvailPhys / 1GB, 2)) GiB. No prompt was submitted."
}
$process = Get-Process -Id $comfyPid
$baseline = [ordered]@{
    run_name = $RunName
    width = $Width
    height = $Height
    frames = $Frames
    fps = 24
    steps = $Steps
    seed = $Seed
    comfyui_pid = $comfyPid
    start_vram_free_bytes = [long]$device.vram_free
    start_host_available_bytes = [long]$memoryStatus.ullAvailPhys
    start_host_used_bytes = [long]($memoryStatus.ullTotalPhys - $memoryStatus.ullAvailPhys)
    start_process_working_set_bytes = [long]$process.WorkingSet64
    started_local = (Get-Date).ToString('o')
}
$baseline | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_metrics.json")

$response = Invoke-RestMethod -Method Post -Uri "$serverUrl/prompt" -ContentType 'application/json' -Body "{`"prompt`":$payload}"
$promptId = [string]$response.prompt_id
if (-not $promptId) { throw "ComfyUI did not return a prompt id: $($response | ConvertTo-Json -Depth 20 -Compress)" }
$samplesPath = Join-Path $logDir "$RunName`_memory.csv"
$started = [System.Diagnostics.Stopwatch]::StartNew()
$done = $false
$failed = $false
$historyEntry = $null

while ($started.Elapsed.TotalMinutes -lt 45) {
    $sampleTime = (Get-Date).ToString('o')
    $gpuRows = @()
    try {
        $gpuRows = @(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory -ErrorAction Stop |
            Where-Object { $_.Name -like "pid_${comfyPid}_luid_*" })
    } catch { }
    $gpuDedicated = if ($gpuRows.Count) { [long](($gpuRows | Measure-Object -Property DedicatedUsage -Sum).Sum) } else { 0 }
    $gpuShared = if ($gpuRows.Count) { [long](($gpuRows | Measure-Object -Property SharedUsage -Sum).Sum) } else { 0 }
    $process = Get-Process -Id $comfyPid -ErrorAction SilentlyContinue
    $memoryStatus = New-Object Phase2MemoryStatus+MEMORYSTATUSEX
    $memoryStatus.dwLength = [Runtime.InteropServices.Marshal]::SizeOf($memoryStatus)
    [void][Phase2MemoryStatus]::GlobalMemoryStatusEx([ref]$memoryStatus)
    [pscustomobject]@{
        sampled_local = $sampleTime
        elapsed_seconds = [math]::Round($started.Elapsed.TotalSeconds, 2)
        comfyui_pid = $comfyPid
        gpu_process_dedicated_bytes = $gpuDedicated
        gpu_process_shared_bytes = $gpuShared
        process_working_set_bytes = if ($process) { [long]$process.WorkingSet64 } else { 0 }
        host_used_bytes = [long]($memoryStatus.ullTotalPhys - $memoryStatus.ullAvailPhys)
    } | Export-Csv -LiteralPath $samplesPath -NoTypeInformation -Append

    try {
        $history = Invoke-RestMethod -Uri "$serverUrl/history/$promptId" -TimeoutSec 2
        $entryProperty = $history.PSObject.Properties[$promptId]
        if ($entryProperty) {
            $historyEntry = $entryProperty.Value
            $status = $historyEntry.status
            if ($status.completed -or $status.status_str -in @('success','error')) {
                $done = $true
                $failed = ($status.status_str -eq 'error' -or $status.completed -and $status.status_str -ne 'success')
                break
            }
        }
    } catch { }
    Start-Sleep -Milliseconds 800
}

if (-not $done) { throw "Timed out waiting for prompt $promptId after 45 minutes. Samples: $samplesPath" }
$historyEntry | ConvertTo-Json -Depth 50 | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_history.json")
$started.Stop()
$result = [ordered]@{
    run_name = $RunName
    prompt_id = $promptId
    status = $historyEntry.status.status_str
    success = (-not $failed)
    elapsed_seconds = [math]::Round($started.Elapsed.TotalSeconds, 2)
    width = $Width
    height = $Height
    frames = $Frames
    fps = 24
    steps = $Steps
    seed = $Seed
    outputs = $historyEntry.outputs
    finished_local = (Get-Date).ToString('o')
}
$result | ConvertTo-Json -Depth 50 | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_result.json")
$result | ConvertTo-Json -Depth 20
if ($failed) { throw "ComfyUI reported a failed execution. Inspect $(Join-Path $logDir "$RunName`_history.json") and comfyui logs." }
