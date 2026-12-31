<#
.SYNOPSIS
    Registers the Bluestock MF Analytics weekly email report task (Monday 8:30 AM IST).
.DESCRIPTION
    Manual execution required. Does NOT auto-register or send emails during development.
    Requires .env / SMTP environment variables to be configured locally first.
#>
param(
    [string]$TaskName = "Bluestock_MF_Weekly_Email_Report",
    [string]$RunTime  = "08:30"
)

$ErrorActionPreference = "Stop"
$ProjectRoot  = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PythonExe    = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$ReportScript = Join-Path $ProjectRoot "scripts\weekly_report.py"
$LogDir       = Join-Path $ProjectRoot "logs"
$StdOutLog    = Join-Path $LogDir "scheduler_weekly_report.log"

if (-not (Test-Path $PythonExe)) {
    throw "Project virtual environment Python not found at: $PythonExe"
}
if (-not (Test-Path $ReportScript)) {
    throw "Weekly report script not found at: $ReportScript"
}
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$CmdArgs = "/c `"`"$PythonExe`" `"$ReportScript`" --send >> `"$StdOutLog`" 2>&1`""
$Action  = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $CmdArgs -WorkingDirectory $ProjectRoot

# Every Monday at 08:30 local time (ensure OS timezone is India Standard Time / UTC+05:30)
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At $RunTime

$Settings = New-ScheduledTaskSettingsSet `
    -MultipleInstances IgnoreNew `
    -RestartCount 1 `
    -RestartInterval (New-TimeSpan -Minutes 15) `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Bluestock MF Analytics V2.0 weekly HTML digest email (Monday 8:30 AM IST)." `
    -Force | Out-Null

Write-Host "Registered scheduled task '$TaskName' (Monday at $RunTime, IST assumed if host TZ is IST)."
Write-Host "Output Log : $StdOutLog"
Write-Host "Remove via : .\scripts\remove_weekly_report_scheduler.ps1 -TaskName '$TaskName'"
