from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recommendation_includes_disclaimer() -> None:
    response = client.post(
        "/api/recommendation",
        json={"symbol": "RELIANCE", "capital": 100000, "entry_price": 2500},
    )
    assert response.status_code == 200
    body = response.json()["recommendation"]
    assert body["success_probability"] < 1
    assert body["evidence"]
    assert {"chart", "indicator", "volume", "risk", "news"}.issubset(
        {item["category"] for item in body["evidence"]}
    )
    assert "not a profit guarantee" in body["disclaimer"].lower()
