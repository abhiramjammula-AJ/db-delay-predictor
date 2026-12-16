from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_predict_late_and_on_time():
    base = {"station_eva": "8000105", "train_type": "ICE", "planned_arrival": "2025-09-12T17:42:00"}
    late = client.post("/predict", json={**base, "prev_departure_delay_min": 8}).json()
    on_time = client.post("/predict", json={**base, "prev_departure_delay_min": 0}).json()
    assert late["is_late"] and not on_time["is_late"]
    assert 0 <= on_time["probability_late"] <= late["probability_late"] <= 1


def test_rejects_negative_delay():
    r = client.post("/predict", json={"station_eva": "1", "train_type": "RE", "planned_arrival": "x", "prev_departure_delay_min": -1})
    assert r.status_code == 422
