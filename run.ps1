Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "        Starting Jivahar Food Donation Platform         " -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

$pyExe = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"

if (-not (Test-Path $pyExe)) {
    $found = Get-Command python -ErrorAction SilentlyContinue
    if ($found) {
        $pyExe = "python"
    } else {
        Write-Host "[ERROR] Python 3.13 not found at $pyExe or in PATH!" -ForegroundColor Red
        exit 1
    }
}

Write-Host "Using Python: $pyExe" -ForegroundColor Green
Write-Host "Server starting at: http://localhost:5000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server.`n"

& $pyExe app.py

