param(
    [ValidateSet('standard','tiled','save-latent','decode-latent')][string]$Mode = 'tiled',
    [Parameter(Mandatory = $true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$RunName,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$LogName = 'phase2a',
    [int]$Width = 384,
    [int]$Height = 384,
    [int]$Frames = 17,
    [int]$Steps = 8,
    [long]$Seed = 20261127,
    [string]$LatentFile = '',
    [int]$TileSize = 256,
    [int]$TileOverlap = 64,
    [int]$TemporalSize = 16,
    [int]$TemporalOverlap = 4
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$serverUrl = 'http://127.0.0.1:8188'
$python = Join-Path $projectRoot 'runtime\py312-rocm102\Scripts\python.exe'
$traceScript = Join-Path $PSScriptRoot 'phase2_ws_trace.py'
$workflowRelative = switch ($Mode) {
    'standard' { 'workflows\phase2_wan22_ti2v5b_i2v_api.json' }
    'tiled' { 'workflows\phase2a_wan22_ti2v5b_tiled_api.json' }
    'save-latent' { 'workflows\phase2a_wan22_ti2v5b_save_latent_api.json' }
    'decode-latent' { 'workflows\phase2a_wan22_decode_latent_api.json' }
}
$workflowPath = Join-Path $projectRoot $workflowRelative
$logDir = Join-Path (Join-Path $projectRoot 'logs') $LogName
$outputDir = Join-Path $projectRoot 'output\phase2'
$inputDir = Join-Path $projectRoot 'runtime\ComfyUI\input'
if (-not (Test-Path -LiteralPath $workflowPath)) { throw "Workflow missing: $workflowPath" }
if (-not (Test-Path -LiteralPath $traceScript)) { throw "WebSocket tracer missing: $traceScript" }

$listener = Get-NetTCPConnection -State Listen -LocalPort 8188 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $listener) { throw 'ComfyUI is not listening on localhost:8188.' }
$comfyPid = [int]$listener.OwningProcess
$workflow = Get-Content -LiteralPath $workflowPath -Raw | ConvertFrom-Json
if ($Mode -in @('standard','tiled','save-latent')) {
    $workflow.'7'.inputs.width = $Width
    $workflow.'7'.inputs.height = $Height
    $workflow.'7'.inputs.length = $Frames
    $workflow.'9'.inputs.steps = $Steps
    $workflow.'9'.inputs.seed = $Seed
    if ($Mode -eq 'tiled') {
        $workflow.'10'.inputs.tile_size = $TileSize
        $workflow.'10'.inputs.overlap = $TileOverlap
        $workflow.'10'.inputs.temporal_size = $TemporalSize
        $workflow.'10'.inputs.temporal_overlap = $TemporalOverlap
    } elseif ($Mode -eq 'save-latent') {
        $workflow.'10'.inputs.filename_prefix = "phase2a/latent/$RunName"
    }
} else {
    if (-not $LatentFile) { throw 'DecodeLatent mode requires -LatentFile with a file staged in ComfyUI input.' }
    if (-not (Test-Path -LiteralPath (Join-Path $inputDir $LatentFile))) { throw "Latent file is not in ComfyUI input: $LatentFile" }
    $workflow.'1'.inputs.latent = $LatentFile
    $workflow.'3'.inputs.tile_size = $TileSize
    $workflow.'3'.inputs.overlap = $TileOverlap
    $workflow.'3'.inputs.temporal_size = $TemporalSize
    $workflow.'3'.inputs.temporal_overlap = $TemporalOverlap
}
if ($workflow.PSObject.Properties['12']) {
    $workflow.'12'.inputs.filename_prefix = "phase2a/$RunName`_wan22_${Width}x${Height}_f${Frames}_s${Steps}_seed${Seed}"
}
if ($workflow.PSObject.Properties['5'] -and $Mode -eq 'decode-latent') {
    $workflow.'5'.inputs.filename_prefix = "phase2a/$RunName`_wan22_${Width}x${Height}_f${Frames}_s${Steps}_seed${Seed}"
}

if (-not ('Phase2AMemoryStatus' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class Phase2AMemoryStatus {
    [StructLayout(LayoutKind.Sequential)]
    public struct MEMORYSTATUSEX {
        public uint dwLength, dwMemoryLoad;
        public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile;
        public ulong ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual;
    }
    [DllImport("kernel32.dll", SetLastError=true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX lpBuffer);
}
'@
}

New-Item -ItemType Directory -Force -Path $logDir, $outputDir | Out-Null
$stats = Invoke-RestMethod -Uri "$serverUrl/system_stats" -TimeoutSec 10
$device = $stats.devices | Where-Object { $_.type -eq 'cuda' } | Select-Object -First 1
$memoryStatus = New-Object Phase2AMemoryStatus+MEMORYSTATUSEX
$memoryStatus.dwLength = [Runtime.InteropServices.Marshal]::SizeOf($memoryStatus)
[void][Phase2AMemoryStatus]::GlobalMemoryStatusEx([ref]$memoryStatus)
$hostAvailableGiB = [math]::Round($memoryStatus.ullAvailPhys / 1GB, 2)
if ($memoryStatus.ullAvailPhys -lt 16GB) {
    throw "16 GiB available-RAM preflight failed: Windows reports $hostAvailableGiB GiB free. No prompt was submitted. Close nonessential applications, then retry."
}

$startProcess = Get-Process -Id $comfyPid
$baseline = [ordered]@{
    run_name = $RunName; mode = $Mode; width = $Width; height = $Height; frames = $Frames; fps = 24
    steps = $Steps; seed = $Seed; comfyui_pid = $comfyPid
    tiled_decode = ($Mode -eq 'tiled' -or $Mode -eq 'decode-latent')
    tile_size = if ($Mode -in @('tiled','decode-latent')) { $TileSize } else { $null }
    tile_overlap = if ($Mode -in @('tiled','decode-latent')) { $TileOverlap } else { $null }
    temporal_size = if ($Mode -in @('tiled','decode-latent')) { $TemporalSize } else { $null }
    temporal_overlap = if ($Mode -in @('tiled','decode-latent')) { $TemporalOverlap } else { $null }
    start_vram_total_bytes = [long]$device.vram_total; start_vram_free_bytes = [long]$device.vram_free
    start_host_total_bytes = [long]$memoryStatus.ullTotalPhys; start_host_available_bytes = [long]$memoryStatus.ullAvailPhys
    start_commit_limit_bytes = [long]$memoryStatus.ullTotalPageFile; start_commit_available_bytes = [long]$memoryStatus.ullAvailPageFile
    start_process_working_set_bytes = [long]$startProcess.WorkingSet64; started_local = (Get-Date).ToString('o')
}
$metricsPath = Join-Path $logDir "$RunName`_metrics.json"
$samplesPath = Join-Path $logDir "$RunName`_memory.csv"
$eventsPath = Join-Path $logDir "$RunName`_events.jsonl"
$baseline | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $metricsPath
Remove-Item -LiteralPath $eventsPath -ErrorAction SilentlyContinue

$clientId = [guid]::NewGuid().ToString()
$wsUrl = "ws://127.0.0.1:8188/ws?clientId=$clientId"
$traceStdout = Join-Path $logDir "$RunName`_trace.stdout.log"
$traceStderr = Join-Path $logDir "$RunName`_trace.stderr.log"
$trace = Start-Process -FilePath $python -ArgumentList @($traceScript,'--url',$wsUrl,'--output',$eventsPath,'--timeout-seconds','2700') `
    -WindowStyle Hidden -PassThru -RedirectStandardOutput $traceStdout -RedirectStandardError $traceStderr
$connected = $false
for ($attempt = 0; $attempt -lt 40 -and -not $connected; $attempt++) {
    Start-Sleep -Milliseconds 250
    if (Test-Path -LiteralPath $eventsPath) { $connected = [bool](Select-String -LiteralPath $eventsPath -Pattern 'monitor_connected' -Quiet) }
    if ($trace.HasExited -and -not $connected) { throw "ComfyUI progress monitor failed to connect. Inspect $traceStderr." }
}
if (-not $connected) { Stop-Process -Id $trace.Id -Force -ErrorAction SilentlyContinue; throw "ComfyUI progress monitor did not connect. Inspect $traceStderr." }

$payload = @{ prompt = $workflow; client_id = $clientId } | ConvertTo-Json -Depth 50 -Compress
$response = Invoke-RestMethod -Method Post -Uri "$serverUrl/prompt" -ContentType 'application/json' -Body $payload
$promptId = [string]$response.prompt_id
if (-not $promptId) { Stop-Process -Id $trace.Id -Force -ErrorAction SilentlyContinue; throw "ComfyUI did not return a prompt id: $($response | ConvertTo-Json -Depth 20 -Compress)" }
$response | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_submitted.json")

$stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
$logicalProcessors = [Environment]::ProcessorCount
$previousCpu = [double]$startProcess.CPU
$previousSample = [datetime]::UtcNow
$historyEntry = $null
$stoppedAtCriticalMemory = $false
$criticalMemoryGiB = 2.0
$resultStatus = 'timeout'

while ($stopwatch.Elapsed.TotalMinutes -lt 45) {
    $sampledLocal = (Get-Date).ToString('o')
    $gpuMemoryRows = @()
    $gpuEngineRows = @()
    try { $gpuMemoryRows = @(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory -ErrorAction Stop | Where-Object { $_.Name -like "pid_${comfyPid}_luid_*" }) } catch { }
    try { $gpuEngineRows = @(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine -ErrorAction Stop | Where-Object { $_.Name -like "pid_${comfyPid}_luid_*" }) } catch { }
    $gpuDedicated = if ($gpuMemoryRows.Count) { [long](($gpuMemoryRows | Measure-Object -Property DedicatedUsage -Sum).Sum) } else { 0 }
    $gpuShared = if ($gpuMemoryRows.Count) { [long](($gpuMemoryRows | Measure-Object -Property SharedUsage -Sum).Sum) } else { 0 }
    $engineUtils = @($gpuEngineRows | ForEach-Object { [double]$_.UtilizationPercentage })
    $engineMax = if ($engineUtils.Count) { [double](($engineUtils | Measure-Object -Maximum).Maximum) } else { 0 }
    $engineSum = if ($engineUtils.Count) { [double](($engineUtils | Measure-Object -Sum).Sum) } else { 0 }
    $computeUtils = @($gpuEngineRows | Where-Object { $_.Name -match 'engtype_Compute' } | ForEach-Object { [double]$_.UtilizationPercentage })
    $computeMax = if ($computeUtils.Count) { [double](($computeUtils | Measure-Object -Maximum).Maximum) } else { 0 }
    $memoryStatus = New-Object Phase2AMemoryStatus+MEMORYSTATUSEX
    $memoryStatus.dwLength = [Runtime.InteropServices.Marshal]::SizeOf($memoryStatus)
    [void][Phase2AMemoryStatus]::GlobalMemoryStatusEx([ref]$memoryStatus)
    $memoryPerf = $null; $pagePerf = $null
    try { $memoryPerf = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory -ErrorAction Stop } catch { }
    try { $pagePerf = Get-CimInstance Win32_PerfFormattedData_PerfOS_PagingFile -Filter "Name='_Total'" -ErrorAction Stop } catch { }

    $process = Get-Process -Id $comfyPid -ErrorAction SilentlyContinue
    $cpuSeconds = if ($process) { [double]$process.CPU } else { $previousCpu }
    $sampleTime = [datetime]::UtcNow
    $intervalSeconds = [math]::Max(0.001, ($sampleTime - $previousSample).TotalSeconds)
    $cpuPctOneCore = [math]::Max(0, (($cpuSeconds - $previousCpu) / $intervalSeconds) * 100)
    $cpuPctMachine = $cpuPctOneCore / $logicalProcessors
    $previousCpu = $cpuSeconds
    $previousSample = $sampleTime

    [pscustomobject]@{
        sampled_local = $sampledLocal; elapsed_seconds = [math]::Round($stopwatch.Elapsed.TotalSeconds,2); comfyui_pid = $comfyPid
        gpu_process_dedicated_bytes = $gpuDedicated; gpu_process_shared_bytes = $gpuShared
        gpu_engine_util_max_pct = $engineMax; gpu_engine_util_sum_pct = $engineSum; gpu_compute_util_max_pct = $computeMax
        process_cpu_seconds = $cpuSeconds; process_cpu_one_core_pct = [math]::Round($cpuPctOneCore,2); process_cpu_machine_pct = [math]::Round($cpuPctMachine,2)
        process_working_set_bytes = if ($process) { [long]$process.WorkingSet64 } else { 0 }
        process_private_bytes = if ($process) { [long]$process.PrivateMemorySize64 } else { 0 }
        host_total_bytes = [long]$memoryStatus.ullTotalPhys; host_available_bytes = [long]$memoryStatus.ullAvailPhys
        commit_limit_bytes = [long]$memoryStatus.ullTotalPageFile; commit_available_bytes = [long]$memoryStatus.ullAvailPageFile
        pages_input_per_sec = if ($memoryPerf) { [long]$memoryPerf.PagesInputPersec } else { $null }
        pages_output_per_sec = if ($memoryPerf) { [long]$memoryPerf.PagesOutputPersec } else { $null }
        page_reads_per_sec = if ($memoryPerf) { [long]$memoryPerf.PageReadsPersec } else { $null }
        page_writes_per_sec = if ($memoryPerf) { [long]$memoryPerf.PageWritesPersec } else { $null }
        pagefile_percent_usage = if ($pagePerf) { [double]$pagePerf.PercentUsage } else { $null }
    } | Export-Csv -LiteralPath $samplesPath -NoTypeInformation -Append

    if ($memoryStatus.ullAvailPhys -lt ($criticalMemoryGiB * 1GB)) {
        $stoppedAtCriticalMemory = $true
        $resultStatus = 'stopped_critical_memory'
        Stop-Process -Id $comfyPid -Force -ErrorAction SilentlyContinue
        break
    }

    try {
        $history = Invoke-RestMethod -Uri "$serverUrl/history/$promptId" -TimeoutSec 2
        $entryProperty = $history.PSObject.Properties[$promptId]
        if ($entryProperty) {
            $historyEntry = $entryProperty.Value
            $status = $historyEntry.status
            if ($status.completed -or $status.status_str -in @('success','error')) {
                $resultStatus = [string]$status.status_str
                break
            }
        }
    } catch { }
    Start-Sleep -Milliseconds 800
}

$stopwatch.Stop()
if ($trace -and -not $trace.HasExited) { Stop-Process -Id $trace.Id -Force -ErrorAction SilentlyContinue }
if ($historyEntry) { $historyEntry | ConvertTo-Json -Depth 50 | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_history.json") }
$samples = @(Import-Csv -LiteralPath $samplesPath -ErrorAction SilentlyContinue)
$peak = [ordered]@{}
if ($samples.Count) {
    $peak = [ordered]@{
        samples = $samples.Count
        peak_gpu_process_dedicated_bytes = [long](($samples | Measure-Object gpu_process_dedicated_bytes -Maximum).Maximum)
        peak_gpu_process_shared_bytes = [long](($samples | Measure-Object gpu_process_shared_bytes -Maximum).Maximum)
        peak_gpu_compute_util_pct = [double](($samples | Measure-Object gpu_compute_util_max_pct -Maximum).Maximum)
        peak_gpu_engine_util_pct = [double](($samples | Measure-Object gpu_engine_util_max_pct -Maximum).Maximum)
        peak_process_cpu_one_core_pct = [double](($samples | Measure-Object process_cpu_one_core_pct -Maximum).Maximum)
        peak_process_working_set_bytes = [long](($samples | Measure-Object process_working_set_bytes -Maximum).Maximum)
        peak_process_private_bytes = [long](($samples | Measure-Object process_private_bytes -Maximum).Maximum)
        min_host_available_bytes = [long](($samples | Measure-Object host_available_bytes -Minimum).Minimum)
        peak_commit_used_bytes = [long](($samples | ForEach-Object { [long]$_.commit_limit_bytes - [long]$_.commit_available_bytes } | Measure-Object -Maximum).Maximum)
        peak_pages_input_per_sec = [long](($samples | Measure-Object pages_input_per_sec -Maximum).Maximum)
        peak_pages_output_per_sec = [long](($samples | Measure-Object pages_output_per_sec -Maximum).Maximum)
        peak_pagefile_percent_usage = [double](($samples | Measure-Object pagefile_percent_usage -Maximum).Maximum)
    }
}
$result = [ordered]@{
    run_name = $RunName; mode = $Mode; prompt_id = $promptId; status = $resultStatus
    success = ($resultStatus -eq 'success'); stopped_at_critical_memory = $stoppedAtCriticalMemory
    elapsed_seconds = [math]::Round($stopwatch.Elapsed.TotalSeconds,2)
    width = $Width; height = $Height; frames = $Frames; fps = 24; steps = $Steps; seed = $Seed
    tile_size = if ($Mode -in @('tiled','decode-latent')) { $TileSize } else { $null }
    tile_overlap = if ($Mode -in @('tiled','decode-latent')) { $TileOverlap } else { $null }
    outputs = if ($historyEntry) { $historyEntry.outputs } else { @{} }
    memory = $peak; finished_local = (Get-Date).ToString('o')
}
$result | ConvertTo-Json -Depth 50 | Set-Content -LiteralPath (Join-Path $logDir "$RunName`_result.json")
$result | ConvertTo-Json -Depth 20
if ($resultStatus -eq 'error') { throw "ComfyUI reported an execution error; inspect the saved history and stage trace." }
if ($stoppedAtCriticalMemory) { throw 'Stopped the MT Video ComfyUI process at less than 2 GiB available RAM to protect the host.' }
if ($resultStatus -notin @('success','error')) { throw "Prompt $promptId did not finish within 45 minutes. Inspect the event trace and memory samples." }
