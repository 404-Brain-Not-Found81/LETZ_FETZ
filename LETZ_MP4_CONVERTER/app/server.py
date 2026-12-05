import json
import mimetypes
import re
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from .media import image_mime
from .trimmer import signature


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True


def create_server(controller, dialog):
    token = secrets.token_urlsafe(32)
    prefix = '/' + token + '/'
    base = controller.base

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def reply(self, body, content_type, status=200):
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)

        def json(self, data, status=200):
            self.reply(json.dumps(data, ensure_ascii=False).encode(), 'application/json; charset=utf-8', status)

        def route(self):
            if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
                return None
            path = urlsplit(self.path).path
            return path[len(prefix):] if path.startswith(prefix) else None

        def media_headers(self, content_type, length, status=200, extra=()):
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(length))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            for k, v in extra:
                self.send_header(k, v)
            self.end_headers()

        def audio_file(self, job):
            path = job['path']
            if signature(path) != job['signature']:
                raise RuntimeError('Quelldatei verändert. Bitte erneut auswählen.')
            with path.open('rb') as f:
                size = os.fstat(f.fileno()).st_size
                first, last = 0, size - 1
                value = self.headers.get('Range')
                extra = [('Accept-Ranges', 'bytes')]
                if value:
                    m = re.fullmatch(r'bytes=(\d*)-(\d*)', value)
                    valid = bool(m and (m[1] or m[2]))
                    if valid:
                        if m[1]:
                            first = int(m[1]); last = min(last, int(m[2])) if m[2] else last
                        else:
                            first = max(0, size - int(m[2]))
                        valid = 0 <= first <= last < size
                    if not valid:
                        self.media_headers('audio/mpeg', 0, 416, [('Content-Range', f'bytes */{size}'), *extra]); return
                    extra.append(('Content-Range', f'bytes {first}-{last}/{size}'))
                remaining = last - first + 1
                self.media_headers('audio/mpeg', remaining, 206 if value else 200, extra)
                if self.command == 'HEAD': return
                f.seek(first)
                while remaining:
                    chunk = f.read(min(remaining, 256*1024))
                    if not chunk: break
                    self.wfile.write(chunk); remaining -= len(chunk)

        def do_HEAD(self):
            route = self.route()
            if route and route.startswith('api/trim/audio/'):
                try: self.audio_file(controller.trimmer.get(route.rsplit('/',1)[1]))
                except (OSError, RuntimeError): self.send_error(404)
            else: self.send_error(404)

        def trim_get(self, route):
            parts = route.split('/')
            if len(parts) != 4:
                self.send_error(404); return
            _, _, kind, ident = parts
            started = False
            try:
                j = controller.trimmer.get(ident)
                if kind == 'waveform':
                    self.json({'peaks': j['peaks'], 'block': j['block'], 'frames': j['frames']})
                elif kind == 'cover':
                    data = j['cover'] or controller.placeholder.read_bytes()
                    self.reply(data, image_mime(data))
                elif kind == 'audio':
                    self.audio_file(j)
                elif kind == 'preview':
                    params = parse_qs(urlsplit(self.path).query)
                    def begin(length):
                        nonlocal started
                        started = True
                        self.media_headers('audio/wav', length)
                    controller.trimmer.preview(ident, float(params['start'][0]), float(params['end'][0]), begin, self.wfile.write)
                else: self.send_error(404)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass
            except Exception as e:
                if not started and kind != 'audio': self.json({'error': str(e)}, 400)
                elif not started and kind == 'audio': self.close_connection = True
                else: self.close_connection = True

        def do_GET(self):
            route = self.route()
            if route is None:
                self.send_error(404)
                return
            if route.startswith('api/trim/'):
                self.trim_get(route)
                return
            if route == 'api/state':
                try:
                    since = int(parse_qs(urlsplit(self.path).query).get('since', ['-1'])[0])
                except ValueError:
                    since = -1
                self.json(controller.state(since))
                return
            if route.startswith('api/cover/'):
                parts = route.split('/')
                if len(parts) == 4 and parts[2] in ('input', 'output'):
                    data = controller.artwork(parts[3], parts[2] == 'output')
                    if data:
                        self.reply(data, image_mime(data))
                    else:
                        self.reply(controller.placeholder.read_bytes(), 'image/png')
                    return
            assets = {'': base / 'web' / 'index.html', 'style.css': base / 'web' / 'style.css',
                      'app.js': base / 'web' / 'app.js', 'trimmer.js': base / 'web' / 'trimmer.js', 'placeholder.png': controller.placeholder,
                      'Logo.png': base / 'assets' / 'Logo.png'}
            if route not in assets:
                self.send_error(404)
                return
            path = assets[route]
            if route == "" and getattr(self.server,"ui_language","de") == "en": path = path.with_name("index.en.html")
            self.reply(path.read_bytes(), mimetypes.guess_type(path.name)[0] or 'application/octet-stream')

        def do_POST(self):
            route = self.route()
            if route is None:
                self.send_error(404)
                return
            if self.headers.get('Origin') != f'http://127.0.0.1:{self.server.server_port}' or self.headers.get_content_type() != 'application/json':
                self.json({'error': 'Ungültiger lokaler Anfrageursprung.'}, 403)
                return
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 4096:
                    raise RuntimeError('Ungültige Anfragegröße.')
                data = json.loads(self.rfile.read(size))
                if route == 'api/select':
                    kind = data.get('kind')
                    if kind not in ('single', 'multiple', 'folder', 'tools'):
                        raise RuntimeError('Unbekannte Auswahl.')
                    state = controller.state(controller.revision)
                    if state['busy'] or state['active'] or state['queued'] or state['analyzing']:
                        raise RuntimeError('Bitte laufende Arbeiten zuerst abschließen.')
                    if kind != 'tools' and not state['tools_ready']:
                        raise RuntimeError('Zuerst FFmpeg importieren.')
                    result = dialog(kind)
                    if result:
                        if kind == 'tools':
                            controller.begin_import(result[0])
                        else:
                            controller.add(result, folder=kind == 'folder')
                elif route == 'api/trim/select':
                    with controller.lock: controller.trimmer.ready()
                    result = dialog('mp3')
                    if result: controller.trimmer.select(result[0])
                elif route == 'api/trim/start':
                    controller.trimmer.start(data.get('id'), data.get('start'), data.get('end'))
                elif route == 'api/limit':
                    controller.set_limit(data.get('value'))
                elif route == 'api/start':
                    controller.start()
                elif route == 'api/clear-inputs':
                    controller.clear_inputs()
                elif route == 'api/clear-outputs':
                    controller.clear_outputs()
                else:
                    self.send_error(404)
                    return
                self.json({'ok': True})
            except Exception as e:
                self.json({'error': str(e)}, 400)

    server = LocalServer(('127.0.0.1', 0), Handler)
    return server, f'http://127.0.0.1:{server.server_port}{prefix}'
