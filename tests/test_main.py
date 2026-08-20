from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_forecast_valid():
    response = client.post("/api/v1/forecast", json={
        "historical_sales": [100.0, 150.0, 200.0],
        "promotional_budget": 500.0,
        "max_inventory_capacity": 1000
    })
    assert response.status_code == 200
    assert "forecast" in response.json()

def test_forecast_invalid_sales():
    response = client.post("/api/v1/forecast", json={
        "historical_sales": [],
        "promotional_budget": 500.0,
        "max_inventory_capacity": 1000
    })
    assert response.status_code == 422