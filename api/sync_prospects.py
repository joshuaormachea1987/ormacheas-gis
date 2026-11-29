"""Endpoint Vercel Serverless (/api/sync_prospects) para sincronizar desde crm.html."""

from http.server import BaseHTTPRequestHandler
import json
import os
import sys
import urllib.error

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from scripts.sync_prospects import sync_all


class handler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        auth = self.headers.get('Authorization', '')
        if not auth.startswith('Bearer ') or len(auth) < 20:
            self._send_json(401, {'error': 'Se requiere sesión administrativa válida.'})
            return

        token = auth.split(' ', 1)[1].strip()
        try:
            result = sync_all(token=token, pages=12)
            self._send_json(200, result)
        except urllib.error.HTTPError as e:
            detail = ''
            try:
                detail = e.read().decode('utf-8', errors='ignore')[:200]
            except Exception:
                pass
            self._send_json(e.code, {'error': f'Error HTTP {e.code} en {e.geturl()}: {detail}'})
        except Exception as e:
            self._send_json(500, {'error': str(e)})
