import pytest
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class RedirectHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/redirect-to':
            qs = urllib.parse.parse_qs(parsed.query)
            target = qs.get('url', [''])[0]
            if target:
                self.send_response(302)
                self.send_header('Location', target)
                self.end_headers()
                return
        self.send_response(404)
        self.end_headers()

@pytest.fixture(scope="module")
def mock_redirect_server():
    server = HTTPServer(('127.0.0.1', 0), RedirectHandler)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()
    server.server_close()
    thread.join()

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

def test_detonate_redirect_url(mock_redirect_server):
    # Test redirect chain capture using local mock server
    test_url = f"{mock_redirect_server}/redirect-to?url=http://example.com"
    response = client.post("/api/v1/sandbox/detonate", json={"url": test_url})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    # redirect_chain should be a JSON string that parses to a list
    chain = json.loads(data["redirect_chain"])
    assert len(chain) > 0
    assert "example.com" in data["final_url"]

