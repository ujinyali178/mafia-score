#!/usr/bin/env python3
import http.server
import json
import os
import sys
import urllib.parse
from predict import predict_match

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FRONTEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')

MATCHES = [
    {"id": 1, "home": "Ivory Coast", "away": "Norway", "date": "2026-07-01", "time": "00:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 1, "away_score": 2},
    {"id": 2, "home": "France", "away": "Sweden", "date": "2026-07-01", "time": "04:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 3, "away_score": 0},
    {"id": 3, "home": "Mexico", "away": "Ecuador", "date": "2026-07-01", "time": "08:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 2, "away_score": 0},
    {"id": 4, "home": "England", "away": "DR Congo", "date": "2026-07-02", "time": "00:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 2, "away_score": 1},
    {"id": 5, "home": "Belgium", "away": "Senegal", "date": "2026-07-02", "time": "04:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 3, "away_score": 2},
    {"id": 6, "home": "USA", "away": "Bosnia", "date": "2026-07-02", "time": "08:00 WIB", "stage": "Round of 32", "status": "finished", "home_score": 2, "away_score": 0},
    {"id": 7, "home": "Spain", "away": "Austria", "date": "2026-07-03", "time": "00:00 WIB", "stage": "Round of 32", "status": "scheduled"},
    {"id": 8, "home": "Portugal", "away": "Croatia", "date": "2026-07-03", "time": "04:00 WIB", "stage": "Round of 32", "status": "live", "home_score": 0, "away_score": 0, "minute": 38},
    {"id": 9, "home": "Switzerland", "away": "Algeria", "date": "2026-07-03", "time": "08:00 WIB", "stage": "Round of 32", "status": "scheduled"},
    {"id": 10, "home": "Australia", "away": "Egypt", "date": "2026-07-03", "time": "12:00 WIB", "stage": "Round of 32", "status": "scheduled"},
    {"id": 11, "home": "Argentina", "away": "Cape Verde", "date": "2026-07-04", "time": "00:00 WIB", "stage": "Round of 32", "status": "scheduled"},
    {"id": 12, "home": "Colombia", "away": "Ghana", "date": "2026-07-04", "time": "04:00 WIB", "stage": "Round of 32", "status": "scheduled"},
]

MIME = {
    '.html': 'text/html',
    '.js': 'application/javascript',
    '.css': 'text/css',
    '.json': 'application/json',
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.ico': 'image/x-icon',
    '.webmanifest': 'application/manifest+json',
}

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # API routes
        if path == '/api/matches':
            self.json_response(MATCHES)
            return

        if path.startswith('/api/predict/'):
            parts = path.split('/')
            if len(parts) >= 5:
                home = urllib.parse.unquote(parts[3])
                away = urllib.parse.unquote(parts[4])
                try:
                    result = predict_match(home, away)
                    self.json_response(result)
                except Exception as e:
                    self.json_error(str(e))
                return
            self.json_error('Invalid path')
            return

        if path == '/api/teams':
            teams = sorted(set(m['home'] for m in MATCHES) | set(m['away'] for m in MATCHES))
            self.json_response({"teams": teams})
            return

        # Static files
        if path == '/':
            path = '/index.html'

        filepath = os.path.join(FRONTEND, path.lstrip('/'))
        if os.path.isfile(filepath):
            ext = os.path.splitext(filepath)[1]
            ctype = MIME.get(ext, 'application/octet-stream')
            with open(filepath, 'rb') as f:
                self.send_response(200)
                self.send_header('Content-Type', ctype)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(f.read())
        else:
            self.send_response(404)
            self.end_headers()

    def json_response(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())

    def json_error(self, msg):
        self.send_response(400)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({"error": msg}).encode())

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    server = http.server.HTTPServer(('0.0.0.0', port), Handler)
    print(f'Mafia API running on http://0.0.0.0:{port}')
    server.serve_forever()
