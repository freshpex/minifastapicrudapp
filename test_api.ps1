# Test script for testing the Raw Materials API

Write-Host "=== Testing Raw Materials API ===" -ForegroundColor Green

# Base URL
$baseUrl = "http://localhost:8000"

Write-Host "`n1. CREATE a new raw material" -ForegroundColor Yellow
$jsonBody = @"
{
  "name": "Rice",
  "quantity": 25,
  "unit": "kg",
  "supplier": "Best Grocers",
  "cost": 6500,
  "minStockLevel": 5,
  "description": "Long grain rice",
  "status": "active",
  "createdBy": "Admin"
}
"@
$createResponse = Invoke-WebRequest -Uri "$baseUrl/raw-materials" -Method POST -ContentType "application/json" -Body $jsonBody -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json
Write-Host ($createResponse | ConvertTo-Json)
$itemId = $createResponse.id
Write-Host "`nCreated item with ID: $itemId" -ForegroundColor Cyan

Write-Host "`n`n2. GET all raw materials" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials" -H "accept: application/json"

Write-Host "`n`n3. GET with supplier filter" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials?supplier=Acme%20Foods" -H "accept: application/json"

Write-Host "`n`n4. GET with status filter" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials?status=active" -H "accept: application/json"

Write-Host "`n`n5. GET specific item by ID" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials/$itemId" -H "accept: application/json"

Write-Host "`n`n6. UPDATE item (reduce quantity)" -ForegroundColor Yellow
$updateBody = '{"quantity":5,"updatedBy":"Enoch"}'
curl.exe -X PUT "$baseUrl/raw-materials/$itemId" -H "Content-Type: application/json" -d '{\"quantity\":5,\"updatedBy\":\"Enoch\"}'

Write-Host "`n`n7. GET updated item to verify" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials/$itemId" -H "accept: application/json"

Write-Host "`n`n8. GET low stock alerts" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials/low-stock/alerts" -H "accept: application/json"

Write-Host "`n`n9. DELETE the item" -ForegroundColor Yellow
curl.exe -X DELETE "$baseUrl/raw-materials/$itemId" -H "accept: application/json"

Write-Host "`n`n10. Verify item was deleted (should return 404)" -ForegroundColor Yellow
curl.exe -X GET "$baseUrl/raw-materials/$itemId" -H "accept: application/json"

Write-Host "`n`n=== Tests Complete ===" -ForegroundColor Green
