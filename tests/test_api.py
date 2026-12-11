from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_enrich_endpoint_in_stub_mode(monkeypatch):
    monkeypatch.setenv("LLM_STUB", "1")

    response = client.post(
        "/enrich",
        json={
            "title": "A Brief History of Time",
            "description": "A popular science book about cosmology.",
        },
    )

    assert response.status_code == 200
    assert response.json()["category"] == "Unsure"
    assert response.json()["confidence"] == 0.2


def test_enrich_rejects_missing_title():
    response = client.post(
        "/enrich",
        json={
            "description": "A popular science book.",
        },
    )

    assert response.status_code == 400
    assert any(
        field["field"] == "title"
        for field in response.json()["fields"]
    )


def test_enrich_rejects_empty_title():
    response = client.post(
        "/enrich",
        json={
            "title": "   ",
            "description": "A book description.",
        },
    )

    assert response.status_code == 400
    assert any(
        field["field"] == "title"
        for field in response.json()["fields"]
    )
