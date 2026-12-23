from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        cookie = self.headers.get("Cookie")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        if cookie is None:
            self.send_header("Set-Cookie", "visitor=dan123")
            body = "First visit: I gave you a cookie\n"
        else:
            body = f"Welcome back, your cookie says: {cookie}\n"
        self.end_headers()
        self.wfile.write(body.encode())

HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
