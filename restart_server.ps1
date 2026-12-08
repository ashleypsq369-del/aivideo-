# Restart AIVideo Studio Server with Fixed Code

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "Restarting AIVideo Studio Server" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

# Stop existing Python/uvicorn processes
Write-Host "`nStopping existing server processes..." -ForegroundColor Yellow
Get-Process | Where-Object { $_.ProcessName -match "python|uvicorn" } | ForEach-Object {
    Write-Host "  Stopping process: $($_.ProcessName) (PID: $($_.Id))" -ForegroundColor Yellow
    Stop-Process -Id $_.Id -Force
}

Start-Sleep -Seconds 2

# Check if stopped
$remaining = Get-Process | Where-Object { $_.ProcessName -match "python|uvicorn" }
if ($remaining) {
    Write-Host "`n⚠️  Some processes still running. Force killing..." -ForegroundColor Red
    $remaining | ForEach-Object {
        Stop-Process -Id $_.Id -Force
    }
}

Write-Host "`n✓ Old server stopped" -ForegroundColor Green

# Start new server with fixed code
Write-Host "`nStarting new server with fixed code..." -ForegroundColor Yellow
Write-Host "  Port: 8080" -ForegroundColor Gray
Write-Host "  URL: http://localhost:8080" -ForegroundColor Gray

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'C:\Users\User\Videos\aivideo'; uvicorn app:app --port 8080"

Start-Sleep -Seconds 3

Write-Host "`n✓ Server restarted!" -ForegroundColor Green
Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "1. Open browser: http://localhost:8080" -ForegroundColor White
Write-Host "2. Go to L001 in Curriculum tab" -ForegroundColor White
Write-Host "3. Click 'Generate Video' (will now create 31 scenes!)" -ForegroundColor White
Write-Host "4. Watch for 'Scene plan: 31 scenes from manuscript' message" -ForegroundColor White
Write-Host "`n✨ The fix is now active!" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
