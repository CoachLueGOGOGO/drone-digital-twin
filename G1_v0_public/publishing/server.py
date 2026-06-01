#!/usr/bin/env python3
"""Simple HTTP server for G1 v0 model viewer.
   Run: python3 server.py [port]
"""
import http.server
import socketserver
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
DIR = os.path.dirname(os.path.abspath(__file__))

class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
    
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]} {args[1]} {args[2]}")

Handler = CORSHandler
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"🚀 G1 v0 Model Viewer running at:")
    print(f"   http://localhost:{PORT}")
    print(f"   http://localhost:{PORT}/index.html  (3D Viewer)")
    print(f"   http://localhost:{PORT}/gallery.html (Gallery)")
    print(f"\n📦 Serving: {DIR}")
    print("Press Ctrl+C to stop")
    httpd.serve_forever()
