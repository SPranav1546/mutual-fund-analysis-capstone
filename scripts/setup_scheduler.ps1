<#
.SYNOPSIS
    Registers the Bluestock Mutual Fund Analytics weekday ETL task (Mon-Fri, 8:00 PM IST).
.DESCRIPTION
    Manual execution required. Does NOT hard-code user paths; resolves project root dynamically.
    Uses the project's .venv Python interpreter, prevents overlapping runs, restarts on failure,
    and writes stdout/stderr logs under logs/.
#>
param(
    [string]$TaskName = "Bluestock_MF_Weekday_ETL",
    [string]$RunTime  = "20:00",
    [switch]$IncludeMetrics
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PythonExe   = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$EtlScript   = Join-Path $ProjectRoot "scripts\etl_pipeline.py"
$LogDir      = Join-Path $ProjectRoot "logs"
$StdOutLog   = Join-Path $LogDir "scheduler_etl.log"

if (-not (Test-Path $PythonExe)) {
    throw "Project virtual environment Python not found at: $PythonExe"
}
if (-not (Test-Path $EtlScript)) {
    throw "ETL script not found at: $EtlScript"
}
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

# Build arguments (uses --fetch-live with verified-mapping gate + holiday check + run history)
$ExtraArgs = if ($IncludeMetrics) { " --include-metrics" } else { "" }
$CmdArgs   = "/c `"`"$PythonExe`" `"$EtlScript`" --fetch-live --quality-check$ExtraArgs >> `"$StdOutLog`" 2>&1`""

$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $CmdArgs -WorkingDirectory $ProjectRoot

# Monday-Friday at 20:00 local time (ensure OS timezone is India Standard Time / UTC+05:30)
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At $RunTime

$Settings = New-ScheduledTaskSettingsSet `
    -MultipleInstances IgnoreNew `
    -RestartCount 2 `
    -RestartInterval (New-TimeSpan -Minutes 15) `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Bluestock MF Analytics V2.0 weekday 8:00 PM IST ETL (holiday-aware, verified AMFI gate)." `
    -Force | Out-Null

Write-Host "Registered scheduled task '$TaskName' (Mon-Fri at $RunTime, IST assumed if host TZ is IST)."
Write-Host "Project Root : $ProjectRoot"
Write-Host "Python       : $PythonExe"
Write-Host "Output Log   : $StdOutLog"
Write-Host "Inspect via  : Get-ScheduledTask -TaskName '$TaskName' | Get-ScheduledTaskInfo"
Write-Host "Remove via   : .\scripts\remove_scheduler.ps1 -TaskName '$TaskName'"
