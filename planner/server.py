"""HTTP boundary class serving static pages and JSON APIs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
from .service import InputError

STATIC_FILES = {
    '/': ('index.html', 'text/html; charset=utf-8'),
    '/index.html': ('index.html', 'text/html; charset=utf-8'),
    '/style.css': ('style.css', 'text/css; charset=utf-8'),
    '/app.js': ('app.js', 'application/javascript; charset=utf-8'),
}


def make_handler(service, static_dir):
    static_dir = Path(static_dir)

    class StudyPlannerHandler(BaseHTTPRequestHandler):
        def _send(self, status, payload, content_type='application/json; charset=utf-8'):
            body = payload if isinstance(payload, bytes) else json.dumps(payload).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def _json_body(self):
            try:
                length = int(self.headers.get('Content-Length', '0'))
            except ValueError:
                raise InputError('Invalid request size.')
            if length < 1 or length > 16384:
                raise InputError('Request must contain JSON (maximum 16 KB).')
            try:
                data = json.loads(self.rfile.read(length))
            except (UnicodeDecodeError, json.JSONDecodeError) as e:
                raise InputError('Invalid JSON request.') from e
            if not isinstance(data, dict):
                raise InputError('Expected a JSON object.')
            return data

        def _route(self, method):
            path = urlsplit(self.path).path
            try:
                if method == 'GET':
                    if path in STATIC_FILES:
                        name, mimetype = STATIC_FILES[path]
                        return self._send(200, (static_dir / name).read_bytes(), mimetype)
                    if path == '/api/subjects':
                        return self._send(200, service.list_subjects())
                    if path == '/api/tasks':
                        return self._send(200, service.list_tasks())
                    if path == '/api/upcoming':
                        return self._send(200, service.upcoming_tasks())
                elif method == 'POST':
                    if path == '/api/subjects':
                        return self._send(201, service.create_subject(self._json_body()))
                    if path == '/api/tasks':
                        return self._send(201, service.create_task(self._json_body()))
                elif method == 'PATCH':
                    match = re.fullmatch(r'/api/tasks/(\d+)/status', path)
                    if match:
                        return self._send(200, service.set_task_status(int(match.group(1)), self._json_body()))
                return self._send(404, {'error': 'Route not found.'})
            except InputError as e:
                return self._send(400, {'error': str(e)})
            except OSError:
                return self._send(500, {'error': 'Internal storage error.'})

        def do_GET(self): self._route('GET')
        def do_POST(self): self._route('POST')
        def do_PATCH(self): self._route('PATCH')
        def log_message(self, fmt, *args):
            # Reduce console noise for a local coursework demonstration.
            pass

    return StudyPlannerHandler


def create_server(service, static_dir, host='127.0.0.1', port=8000):
    return ThreadingHTTPServer((host, port), make_handler(service, static_dir))
