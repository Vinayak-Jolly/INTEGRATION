# API Test Script for Outbound Machine Plugin
# Run this after starting the server with: python -m uvicorn main:app --reload

$BASE_URL = "http://127.0.0.1:8000"

Write-Host "`n=== 1. Root Endpoint ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/" -Method Get | ConvertTo-Json

Write-Host "`n=== 2. Health Check ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/plugin/health" -Method Get | ConvertTo-Json

Write-Host "`n=== 3. Initialize Plugin ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/plugin/init" -Method Post | ConvertTo-Json

Write-Host "`n=== 4. Send Goal Event ===" -ForegroundColor Cyan
$goalEvent = @{
    type = "goal_created"
    goal = "Hire backend intern"
} | ConvertTo-Json
Invoke-RestMethod -Uri "$BASE_URL/plugin/handle_event" -Method Post -Body $goalEvent -ContentType "application/json" | ConvertTo-Json

Write-Host "`n=== 5. Tick 1 (planning -> outreach) ===" -ForegroundColor Cyan
$tickEvent = @{
    type = "tick"
} | ConvertTo-Json
Invoke-RestMethod -Uri "$BASE_URL/plugin/handle_event" -Method Post -Body $tickEvent -ContentType "application/json" | ConvertTo-Json -Depth 3

Write-Host "`n=== 6. Tick 2 (wait_response) ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/plugin/handle_event" -Method Post -Body $tickEvent -ContentType "application/json" | ConvertTo-Json -Depth 3

Write-Host "`n=== 7. Tick 3 (wait_response) ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/plugin/handle_event" -Method Post -Body $tickEvent -ContentType "application/json" | ConvertTo-Json -Depth 3

Write-Host "`n=== 8. Tick 4 (complete) ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "$BASE_URL/plugin/handle_event" -Method Post -Body $tickEvent -ContentType "application/json" | ConvertTo-Json -Depth 3

Write-Host "`n✅ API Test Complete!" -ForegroundColor Green
