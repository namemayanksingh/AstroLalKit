$ErrorActionPreference='Stop'
$root='C:\Users\Mayank\Desktop\AstroLalKitab\sales-monitor'
$python='C:\Users\Mayank\Desktop\AstroLalKitab\.venv\Scripts\python.exe'
$script=Join-Path $root 'daily_fetch_and_refresh.py'
$backend='https://astrolalkit-production.up.railway.app'
$args='"{0}" --mode test --backend {1}' -f $script,$backend
$action=New-ScheduledTaskAction -Execute $python -Argument $args -WorkingDirectory $root
$trigger=New-ScheduledTaskTrigger -Daily -At 7:30AM
$settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
Register-ScheduledTask -TaskName 'LalKitLensSalesMonitor-TestDaily' -Action $action -Trigger $trigger -Settings $settings -Description 'Fetch protected TEST-only Lal Kitab Lens backend export and refresh isolated workbook daily; missing token fails closed' -Force
Write-Host 'Scheduled TEST-only protected backend sales fetch + workbook refresh daily at 07:30. Configure LKL_SALES_EXPORT_TOKEN_TEST in Windows user environment before it can fetch.'
