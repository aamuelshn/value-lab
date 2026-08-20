from fastapi.testclient import TestClient

from index import app

client = TestClient(app)


def test_home_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "Diamond Value Lab" in response.text


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_batter_estimate():
    response = client.post("/api/estimate", json={"role":"batter","age":27,"plate_appearances":620,"hits":160,"home_runs":28,"runs":88,"rbi":92,"walks":65,"strikeouts":135,"stolen_bases":12,"ops":.835})
    assert response.status_code == 200
    assert response.json()["estimate"]["midpoint"] > 0


def test_invalid_profile_is_rejected():
    response = client.post("/api/estimate", json={"role":"pitcher","age":12})
    assert response.status_code == 422
