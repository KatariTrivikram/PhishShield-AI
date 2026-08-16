from http.server import BaseHTTPRequestHandler, HTTPServer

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

if __name__ == "__main__":
    port = 9090
    print(f"Starting test cloaking server on port {port}...")
    print("This server returns different content based on the User-Agent header (Googlebot vs normal).")
    server = HTTPServer(('127.0.0.1', port), CloakingTestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()
