# PowerShell startup script for Digital Love Letter
Set-Location -Path $PSScriptRoot

Write-Host "========================================================" -ForegroundColor Magenta
Write-Host "  Starting Digital Love Letter Django Server..." -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Magenta
Write-Host ""
Write-Host "Website URL : http://127.0.0.1:8000/" -ForegroundColor Cyan
Write-Host "Admin Portal: http://127.0.0.1:8000/admin/" -ForegroundColor Cyan
Write-Host "  Username  : admin" -ForegroundColor Green
Write-Host "  Password  : adminpassword123" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Gray
Write-Host ""

python manage.py runserver 127.0.0.1:8000
