# PowerShell startup script for Digital Love Letter
Set-Location -Path $PSScriptRoot

$py = "python"
if (Test-Path ".venv\Scripts\python.exe") { $py = ".venv\Scripts\python.exe" }

Write-Host "========================================================" -ForegroundColor Magenta
Write-Host "  Starting Digital Love Letter Django Server..." -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Magenta
Write-Host ""

& $py manage.py check
if ($LASTEXITCODE -ne 0) { Write-Host "Error found in Django configuration." -ForegroundColor Red; exit $LASTEXITCODE }
& $py manage.py migrate --noinput

Write-Host ""
Write-Host "Website URL : http://127.0.0.1:8000/" -ForegroundColor Cyan
Write-Host "Your letters: http://127.0.0.1:8000/dashboard/" -ForegroundColor Cyan
Write-Host "Admin Portal: http://127.0.0.1:8000/admin/" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Gray
Write-Host ""

& $py manage.py runserver 127.0.0.1:8000
