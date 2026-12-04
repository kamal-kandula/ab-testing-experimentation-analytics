from fastapi.testclient import TestClient
from ab_testing_experimentation_analytics.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint_returns_domain_result():
    response = client.post("/analyze", json={"records": [{"user_id":"u1","variant":"control","converted":false},{"user_id":"u2","variant":"treatment","converted":true}]})
    assert response.status_code == 200
    assert "result" in response.json()
    assert response.json()["result"] is not None


def test_invalid_payload_returns_422():
    response = client.post("/analyze", json={"records": "not-a-list"})
    assert response.status_code == 422
