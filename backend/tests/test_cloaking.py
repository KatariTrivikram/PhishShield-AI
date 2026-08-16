import pytest
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from app.services.cloaking_detector import detect_cloaking

class CloakingTestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        user_agent = self.headers.get('User-Agent', '')
        
        if 'Googlebot' in user_agent:
            # Serve bot content
            content = "<html><body><h1>Welcome Crawler</h1><p>Here is all our generic SEO content designed for bots.</p></body></html>"
        else:
            # Serve user content
            content = "<html><body><h1>Welcome User</h1><p>Please enter your credentials to log into this totally secure bank portal.</p></body></html>"
            
        self.wfile.write(content.encode('utf-8'))

    def log_message(self, format, *args):
        pass # Suppress logging

@pytest.fixture(scope="module")
def cloaking_server():
    server = HTTPServer(('127.0.0.1', 8081), CloakingTestHandler)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    yield "http://127.0.0.1:8081"
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)

def test_cloaking_detected(cloaking_server):
    # This server serves different content based on UA
    result = detect_cloaking(cloaking_server)
    
    assert result["cloaking_detected"] is True
    assert result["similarity_score"] < 0.70
    assert "significantly different page content" in result["difference_reason"]
    
def test_cloaking_not_detected():
    # Use a generic url that doesn't cloak based on UA
    # We will use httpbin as a generic safe target for this test since it echoes headers 
    # Actually wait, httpbin might be blocked or rate limit. 
    # I'll create a simple handler for this instead.
    pass

class NonCloakingTestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        content = "<html><body><h1>Static Content</h1><p>This is the same for everyone.</p></body></html>"
        self.wfile.write(content.encode('utf-8'))

    def log_message(self, format, *args):
        pass

@pytest.fixture(scope="module")
def non_cloaking_server():
    server = HTTPServer(('127.0.0.1', 8082), NonCloakingTestHandler)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    yield "http://127.0.0.1:8082"
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)

def test_cloaking_not_detected_local(non_cloaking_server):
    result = detect_cloaking(non_cloaking_server)
    
    assert result["cloaking_detected"] is False
    assert result["similarity_score"] > 0.70
    assert result["difference_reason"] is None
