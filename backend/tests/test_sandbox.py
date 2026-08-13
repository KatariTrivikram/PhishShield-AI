from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_detonate_safe_url():
    # Test detonating example.com
    response = client.post("/api/v1/sandbox/detonate", json={"url": "http://example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["final_url"] is not None
    assert "example.com" in data["final_url"]
    assert data["screenshot_path"] is not None
    assert data["page_title"] is not None
    assert "Example Domain" in data["page_title"]

def test_detonate_unreachable_url():
    # Test detonating a non-existent domain
    response = client.post("/api/v1/sandbox/detonate", json={"url": "http://this-does-not-exist.localdomain"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["unreachable", "error"]
    assert data["screenshot_path"] is None

def test_detonate_redirect_url():
    # Test redirect chain capture using httpbin (redirects to the absolute URL)
    response = client.post("/api/v1/sandbox/detonate", json={"url": "http://httpbin.org/redirect-to?url=http://example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    # redirect_chain should be a JSON string that parses to a list
    import json
    chain = json.loads(data["redirect_chain"])
    assert len(chain) > 0
    assert "example.com" in data["final_url"]
