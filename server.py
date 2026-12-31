#!/usr/bin/env python3
"""HTTP demo wrapper: serves Bounty Radar brief on port 8080."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent import brief

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = ("<html><head><title>Bounty Radar</title></head><body>"
                "<h1>Bounty Radar</h1><pre>" + brief() + "</pre>"
                "<p>Running on a Fly.io Sprite with a Sprites connector. "
                "Free-entry contests only.</p></body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), H).serve_forever()
