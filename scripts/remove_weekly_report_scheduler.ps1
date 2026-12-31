<#
.SYNOPSIS
    Disables or removes the Bluestock MF Analytics weekly email report scheduled task.
#>
param(
    [string]$TaskName = "Bluestock_MF_Weekly_Email_Report",
    [switch]$DisableOnly
)

$ErrorActionPreference = "Stop"
$Task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if (-not $Task) {
    Write-Host "Scheduled task '$TaskName' does not exist."
    exit 0
}

if ($DisableOnly) {
    Disable-ScheduledTask -TaskName $TaskName | Out-Null
    Write-Host "Disabled scheduled task '$TaskName'."
} else {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed scheduled task '$TaskName'."
}
