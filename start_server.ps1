# Start Flask API Server

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Starting Number Plate Detection API" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Set environment variable to fix OpenMP issue
$env:KMP_DUPLICATE_LIB_OK = "TRUE"

Write-Host "Server will run on: http://localhost:5000" -ForegroundColor Green
Write-Host ""
Write-Host "Available endpoints:" -ForegroundColor Yellow
Write-Host "  GET  /health  - Health check" -ForegroundColor White
Write-Host "  POST /detect  - Detect plates from image" -ForegroundColor White
Write-Host ""
Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the Flask app
python app.py
