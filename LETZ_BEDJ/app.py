"""Local media server. No database, media copies, waveform cache or index."""
import argparse
import concurrent.futures
import errno
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import select
import socket
import stat
import subprocess
import sys
import threading
import time
if __package__:
    from .browser_start import open_tab
else:
    from browser_start import open_tab
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import numpy as np
from mutagen import MutagenError, File as MediaInfo
from mutagen.id3 import ID3, PictureType

ROOT = Path(__file__).resolve().parent
WEB = ROOT / 'web'
CONFIG = ROOT / 'settings.json'
try:
    from letz_fetz.config import detect_threads
except ImportError:
    def detect_threads():
        count = getattr(os, 'process_cpu_count', lambda: None)()
        if not count:
            try: count = len(os.sched_getaffinity(0))
            except (AttributeError, OSError): count = os.cpu_count()
        count = max(1, count or 1)
        return count, max(1, count - 1)
CPU, WORKERS = detect_threads()
POOL = concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS, thread_name_prefix='audio')
# At most two deck analyses; single-thread CPU systems serialize them.
WAVE_SLOTS = min(2, WORKERS)
FF_THREADS = max(1, WORKERS // WAVE_SLOTS)
# Partition the decode budget across the two independent decks (including odd budgets).
DECK_THREADS = {'A': FF_THREADS + (WORKERS % WAVE_SLOTS), 'B': FF_THREADS}
SLOTS = threading.BoundedSemaphore(WAVE_SLOTS)
DIALOG_LOCK = threading.Lock()
JOB_LOCK = threading.Lock()
JOBS = {'A': None, 'B': None}
SECRET = secrets.token_bytes(32)
PREFIX = '/' + secrets.token_urlsafe(24)
CREATE_FLAGS = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
ANALYSIS_FLAGS = CREATE_FLAGS | getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
FF_DIR = None

class Cancelled(Exception): pass

def ff_paths(folder):
    p = Path(folder)
    suffix = '.exe' if os.name == 'nt' else ''
    paths = tuple(p / (name + suffix) for name in ('ffmpeg','ffplay','ffprobe'))
    if not all(x.is_file() for x in paths):
        raise ValueError('Der Ordner muss ffmpeg, ffplay und ffprobe enthalten (Windows: .exe).')
    def check(binary):
        subprocess.run([str(binary), '-version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=True, creationflags=CREATE_FLAGS)
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(WORKERS, len(paths))) as pool:
        list(pool.map(check, paths))
    return paths

def set_ffmpeg(folder):
    global FF_DIR
    folder = str(Path(folder).resolve())
    ff_paths(folder)
    CONFIG.write_text(json.dumps({'ffmpeg_dir': folder}, ensure_ascii=False), encoding='utf-8')
    FF_DIR = folder

def load_config():
    global FF_DIR
    try:
        folder = json.loads(CONFIG.read_text(encoding='utf-8'))['ffmpeg_dir']
        ff_paths(folder)
        FF_DIR = folder
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        FF_DIR = None

def signature(path):
    return hmac.new(SECRET, path.encode('utf-8'), hashlib.sha256).hexdigest()

def media_record(path):
    p = Path(path).resolve(strict=True)
    info = p.stat()
    if not stat.S_ISREG(info.st_mode) or p.suffix.lower() not in ('.mp3','.mp4'):
        raise ValueError('Nur MP3 und MP4 werden unterstützt.')
    s = str(p)
    return {'path': s, 'name': p.name, 'type': p.suffix.lower()[1:], 'key': signature(s), 'size': info.st_size}

def authorized_path(q, *, check_file=True):
    path, key = q.get('path',[''])[0], q.get('key',[''])[0]
    if not hmac.compare_digest(signature(path), key):
        raise PermissionError('Dateipfad nicht freigegeben.')
    p = Path(path)
    if p.suffix.lower() not in ('.mp3','.mp4') or check_file and not p.is_file():
        raise FileNotFoundError('Originaldatei nicht mehr verfügbar.')
    return p

def artwork(path):
    """Read only embedded ID3 images; never modify the original or follow linked URLs."""
    if path.suffix.lower() != '.mp3':
        raise ValueError('Titelbilder sind nur für MP3 vorgesehen.')
    try:
        pictures = ID3(path).getall('APIC')
    except (MutagenError, OSError, ValueError):
        pictures = []
    # Prefer the front cover. Recognize actual raster bytes, not a claimed MIME type.
    for picture in sorted(pictures, key=lambda p: p.type != PictureType.COVER_FRONT):
        data = picture.data
        if picture.mime == '-->': continue
        if data.startswith(b'\xff\xd8\xff'): return data, 'image/jpeg'
        if data.startswith(b'\x89PNG\r\n\x1a\n'): return data, 'image/png'
        if data.startswith((b'GIF87a', b'GIF89a')): return data, 'image/gif'
        if data[:4] == b'RIFF' and data[8:12] == b'WEBP': return data, 'image/webp'
        if data.startswith(b'BM'): return data, 'image/bmp'
    return (WEB / 'Logo.png').read_bytes(), 'image/png'

def native_dialog(mode, disconnected):
    if not DIALOG_LOCK.acquire(blocking=False):
        raise ValueError('Ein Auswahldialog ist bereits geöffnet.')
    try:
        with subprocess.Popen([sys.executable, '-B', str(ROOT/'dialogs.py'), mode],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                              encoding='utf-8', creationflags=CREATE_FLAGS) as proc:
            try:
                while True:
                    try:
                        stdout, stderr = proc.communicate(timeout=.25)
                        break
                    except subprocess.TimeoutExpired:
                        if disconnected():
                            raise Cancelled()
                if proc.returncode:
                    raise RuntimeError('Dateiauswahl fehlgeschlagen: ' + stderr.strip())
                return json.loads(stdout)
            finally:
                if proc.poll() is None:
                    proc.kill()
    finally:
        DIALOG_LOCK.release()

def import_paths(mode, selected):
    if not selected:
        return []
    # Local directory traversal: a single scandir/stat per entry, avoiding
    # realpath resolution for every ordinary file. Symlinks use the original
    # validation; directory symlinks are not recursively followed.
    def record_resolved(path, info):
        suffix = os.path.splitext(path)[1].lower()
        if suffix not in ('.mp3', '.mp4') or not stat.S_ISREG(info.st_mode):
            return None
        return {'path': path, 'name': os.path.basename(path), 'type': suffix[1:],
                'key': signature(path), 'size': info.st_size}

    def read(path):
        try: return media_record(path)
        except (OSError, ValueError): return None

    def local_records(root):
        stack = [root]
        while stack:
            base = stack.pop()
            try:
                with os.scandir(base) as entries:
                    for entry in entries:
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                # Windows directory junctions can introduce cycles.
                                if not getattr(entry, 'is_junction', lambda: False)():
                                    stack.append(entry.path)
                            elif os.path.splitext(entry.name)[1].lower() in ('.mp3', '.mp4'):
                                item = read(entry.path) if entry.is_symlink() else record_resolved(entry.path, entry.stat(follow_symlinks=False))
                                if item is not None:
                                    yield item
                        except OSError:
                            continue
            except OSError:
                continue

    def parallel_records(paths):
        from itertools import islice
        source = iter(paths)
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
            while batch := list(islice(source, WORKERS * 4)):
                yield from (record for record in pool.map(read, batch) if record is not None)

    def network_path(path):
        return os.name == 'nt' and os.fspath(path).startswith(('\\\\', '//'))

    if mode == 'folder':
        root = str(Path(selected).resolve())
        if network_path(root):
            paths = (Path(base)/name for base, _, names in os.walk(root, followlinks=False)
                     for name in names if Path(name).suffix.lower() in ('.mp3','.mp4'))
            result = parallel_records(paths)
        else:
            result = local_records(root)
    elif WORKERS > 1 and any(network_path(path) for path in selected):
        result = parallel_records(selected)
    else:
        result = (record for path in selected if (record := read(path)) is not None)
    return sorted(result, key=lambda x: (x['name'].casefold(), x['path'].casefold()))

def cancel(deck):
    with JOB_LOCK:
        if JOBS[deck]: JOBS[deck].set()
        JOBS[deck] = None

def new_job(deck):
    with JOB_LOCK:
        if JOBS[deck]: JOBS[deck].set()
        event = threading.Event()
        JOBS[deck] = event
        return event

def clear_job(deck, event):
    with JOB_LOCK:
        if JOBS[deck] is event: JOBS[deck] = None

def waveform(path, event, bins=1000, threads=None):
    if not FF_DIR: raise ValueError('Zuerst den FFmpeg-Ordner festlegen.')
    while not SLOTS.acquire(timeout=.1):
        if event.is_set(): raise Cancelled()
    proc = None
    try:
        if event.is_set(): raise Cancelled()
        suffix = '.exe' if os.name == 'nt' else ''
        ffmpeg, ffprobe = (str(Path(FF_DIR)/(n+suffix)) for n in ('ffmpeg','ffprobe'))
        command = [ffprobe,'-v','error','-select_streams','a:0','-show_entries',
                   'stream=duration:format=duration','-of','json',str(path)]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              creationflags=ANALYSIS_FLAGS) as probe:
            deadline = time.monotonic() + 30
            try:
                while True:
                    if event.is_set(): raise Cancelled()
                    if time.monotonic() >= deadline: raise subprocess.TimeoutExpired(command, 30)
                    try:
                        stdout, _ = probe.communicate(timeout=.25)
                        break
                    except subprocess.TimeoutExpired:
                        continue
                if probe.returncode: raise subprocess.CalledProcessError(probe.returncode, command)
            finally:
                if probe.poll() is None: probe.kill()
        if event.is_set(): raise Cancelled()
        info = json.loads(stdout)
        if not info.get('streams'): raise ValueError('Datei enthält keine Audiospur.')
        # Format duration aligns the waveform with the browser media timeline.
        duration = next((float(x) for x in (info.get('format',{}).get('duration'), info['streams'][0].get('duration')) if x not in (None,'N/A') and math.isfinite(float(x)) and float(x)>0), None)
        if duration is None: raise ValueError('Mediendauer konnte nicht ermittelt werden.')
        rate = 24000
        samples_per_bin = max(1, math.ceil(duration*rate/bins))
        peaks = np.zeros(bins, dtype=np.float32)
        proc = subprocess.Popen([ffmpeg,'-nostdin','-v','error','-threads',str(threads or FF_THREADS),'-filter_threads','1','-i',str(path),'-map','0:a:0','-vn','-sn','-dn','-ac','2','-ar',str(rate),'-f','f32le','pipe:1'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=ANALYSIS_FLAGS)
        offset = 0
        while True:
            if event.is_set(): raise Cancelled()
            raw = proc.stdout.read(262144)
            if not raw: break
            if len(raw)%8: raise ValueError('Unvollständige PCM-Daten.')
            samples = np.frombuffer(raw, dtype='<f4')
            values = np.maximum(np.abs(samples[::2]), np.abs(samples[1::2]))
            # Vectorized bin reduction; only the current block and result are held.
            start = offset//samples_per_bin
            cuts = np.arange(samples_per_bin-offset%samples_per_bin, len(values), samples_per_bin)
            reduced = np.maximum.reduceat(values, np.r_[0,cuts])
            count = min(len(reduced), bins-start)
            if count > 0: np.maximum(peaks[start:start+count], reduced[:count], out=peaks[start:start+count])
            offset += len(values)
        if proc.wait(timeout=10) != 0: raise ValueError('FFmpeg konnte die Audiospur nicht vollständig dekodieren.')
        if not offset: raise ValueError('Audiospur enthält keine Samples.')
        return {'peaks': np.nan_to_num(peaks, nan=0.0, posinf=1.0, neginf=0.0).clip(0,1).round(4).tolist(), 'duration': duration}
    finally:
        if proc is not None:
            if proc.poll() is None: proc.kill()
            proc.wait()
            proc.stdout.close()
        SLOTS.release()

ASSETS = {'': ('index.html','text/html; charset=utf-8'), 'index.html': ('index.html','text/html; charset=utf-8'), 'style.css': ('style.css','text/css; charset=utf-8'), 'app.js': ('app.js','application/javascript; charset=utf-8'), 'native_media.js': ('native_media.js','application/javascript; charset=utf-8'), 'Logo.png': ('Logo.png','image/png'), 'player.html': ('player.html','text/html; charset=utf-8'), 'player.js': ('player.js','application/javascript; charset=utf-8'), 'player.css': ('player.css','text/css; charset=utf-8')}

class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, fmt, *args): pass
    def reply(self, status, data, mime='application/json; charset=utf-8', head=False, headers=()):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; media-src " + ("'none'" if self.server.native else "'self'") + "; connect-src 'self'; object-src 'none'; frame-ancestors 'none'")
        for k,v in headers: self.send_header(k,v)
        self.end_headers()
        if not head: self.wfile.write(data)
    def json(self,status,data): self.reply(status,json.dumps(data,ensure_ascii=False,allow_nan=False).encode())
    def route(self):
        if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}': raise PermissionError('Ungültiger Host.')
        u=urlsplit(self.path)
        if not u.path.startswith(PREFIX+'/'): raise PermissionError('Ungültige Sitzung.')
        return u.path[len(PREFIX)+1:],parse_qs(u.query)
    def do_HEAD(self): self.handle_get(True)
    def do_GET(self): self.handle_get(False)
    def handle_get(self,head):
        try:
            route,q=self.route()
            if route in ASSETS:
                filename,mime=ASSETS[route]
                if filename == "index.html" and getattr(self.server,"ui_language","de") == "en": filename = "index.en.html"
                self.reply(200,(WEB/filename).read_bytes(),mime,head)
            elif route=='media' and not self.server.native: self.stream(authorized_path(q, check_file=False),head)
            elif route=='api/session' and not head: self.watch_tab()
            elif route=='artwork':
                data,mime=artwork(authorized_path(q)); self.reply(200,data,mime,head)
            elif route=='api/status' and not head:
                self.server.config_ready.wait()
                self.json(200,{'cpu':CPU,'workers':WORKERS,'ffmpeg':FF_DIR})
            else: self.reply(404,b'Not found','text/plain',head)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): self.close_connection=True
        except PermissionError as e: self.reply(403,str(e).encode(),'text/plain',head)
        except (OSError, ValueError, subprocess.SubprocessError) as e: self.reply(404,str(e).encode(),'text/plain',head)
    def do_POST(self):
        try:
            route,_=self.route()
            origin=self.headers.get('Origin')
            if origin and origin != f'http://127.0.0.1:{self.server.server_port}': raise PermissionError('Ungültiger Ursprung.')
            if self.headers.get('Content-Type','').split(';')[0]!='application/json': raise ValueError('JSON erforderlich.')
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536: raise ValueError('Ungültige Anfragegröße.')
            data=json.loads(self.rfile.read(size))
            if route=='api/import':
                mode=data['mode']
                if mode not in ('files','folder'): raise ValueError('Ungültige Auswahl.')
                self.json(200,{'files':import_paths(mode,self.server.dialog(mode, self.request_abandoned))})
            elif route=='api/ffmpeg':
                self.server.config_ready.wait()
                folder=self.server.dialog('ffmpeg', self.request_abandoned)
                if folder: set_ffmpeg(folder)
                self.json(200,{'ffmpeg':FF_DIR})
            elif route=='api/duration':
                path=authorized_path({'path':[data['path']],'key':[data['key']]})
                # Container metadata only; no AV playback through HTTP in Qt.
                try:
                    info=MediaInfo(path)
                    duration=float(info.info.length) if info is not None else 0.
                except (MutagenError, ValueError, OSError, AttributeError):
                    duration=0.
                if duration<=0:
                    self.server.config_ready.wait()
                    if FF_DIR:
                        probe=Path(FF_DIR)/('ffprobe.exe' if os.name=='nt' else 'ffprobe')
                        result=subprocess.run([str(probe), '-v', 'error', '-show_entries', 'format=duration',
                                               '-of', 'default=noprint_wrappers=1:nokey=1', str(path)],
                                              capture_output=True, timeout=15, check=True, creationflags=CREATE_FLAGS)
                        duration=float(result.stdout.strip())
                self.json(200, {'duration':duration if math.isfinite(duration) and duration>0 else None})
            elif route in ('api/wave','api/cancel'):
                deck=data['deck']
                if deck not in JOBS: raise ValueError('Ungültiges Deck.')
                if route=='api/cancel': cancel(deck); self.json(200,{'ok':True}); return
                path=authorized_path({'path':[data['path']],'key':[data['key']]})
                event=new_job(deck)
                try:
                    future = POOL.submit(waveform, path, event, threads=DECK_THREADS[deck])
                    while True:
                        try:
                            result = future.result(timeout=.25)
                            break
                        except concurrent.futures.TimeoutError:
                            if self.peer_closed(0):
                                event.set()
                                future.cancel()
                                self.close_connection = True
                                return
                finally:
                    event.set()
                    clear_job(deck,event)
                self.json(200,result)
            else: self.json(404,{'error':'Unbekannte Anfrage.'})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): self.close_connection=True
        except Cancelled:
            if not self.request_abandoned():
                self.json(409,{'error':'Vorgang abgebrochen.'})
        except PermissionError as e: self.json(403,{'error':str(e)})
        except (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as e: self.json(400,{'error':str(e)})
    def peer_closed(self, timeout):
        try:
            readable, _, _ = select.select([self.connection], [], [], timeout)
            return bool(readable) and not self.connection.recv(1, socket.MSG_PEEK)
        except OSError as exc:
            if client_disconnected(exc):
                return True
            raise

    def request_abandoned(self):
        return self.server.stopping.is_set() or self.peer_closed(0)

    def watch_tab(self):
        if not self.server.attach_tab():
            self.reply(503, b'')
            return
        self.close_connection = True
        try:
            self.connection.settimeout(3)
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Connection', 'close')
            self.end_headers()
            while not self.server.stopping.is_set():
                self.wfile.write(b': connected\n\n')
                if self.peer_closed(2):
                    break
        except TimeoutError:
            pass
        finally:
            self.server.detach_tab()

    def stream(self,path,head,mime=None):
        with path.open('rb', buffering=0) as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise FileNotFoundError('Originaldatei nicht mehr verfügbar.')
            size = info.st_size
            start,end=0,size-1
            rng=self.headers.get('Range')
            if rng:
                m=re.fullmatch(r'bytes=(\d*)-(\d*)',rng.strip())
                if m and (m[1] or m[2]) and size:
                    if m[1]: start=int(m[1]); end=min(int(m[2]),size-1) if m[2] else size-1
                    else: start=max(0,size-int(m[2]))
                else: start=size
                if start>=size or start>end:
                    self.reply(416,b'',head=head,headers=(('Content-Range',f'bytes */{size}'),('Accept-Ranges','bytes'))); return
            self.send_response(206 if rng else 200)
            self.send_header('Content-Type',mime or ('audio/mpeg' if path.suffix.lower()=='.mp3' else 'video/mp4'))
            self.send_header('Content-Length',str(max(0,end-start+1)))
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            if rng: self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
            self.end_headers()
            if head: return
            remaining=end-start+1
            if remaining <= 0: return
            self.wfile.flush()
            # Native sendfile on supported platforms, bounded readinto elsewhere.
            if hasattr(os, 'sendfile'):
                try:
                    sent=self.connection.sendfile(f,offset=start,count=remaining)
                    if sent!=remaining: self.close_connection=True
                    return
                except (NotImplementedError, AttributeError):
                    pass
            f.seek(start)
            buffer=bytearray(min(262144,remaining))
            view=memoryview(buffer)
            while remaining>0:
                n=f.readinto(view[:min(len(buffer),remaining)])
                if not n: self.close_connection=True; break
                self.wfile.write(view[:n]); remaining-=n

def client_disconnected(exc):
    # Windows reports aborted/reset sockets as 10053/10054. Do not mask other failures.
    return isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)) or (
        isinstance(exc, OSError) and (getattr(exc, 'winerror', None) in (10053, 10054) or
        exc.errno in (errno.EPIPE, errno.ECONNRESET, errno.ECONNABORTED, 10053, 10054)))

class Server(ThreadingHTTPServer):
    daemon_threads = True
    timeout = .5

    def __init__(self, address, handler, dialog=native_dialog, *, native=False):
        super().__init__(address, handler)
        self.dialog = dialog
        self.config_ready = threading.Event()
        self.config_ready.set()
        self.tab_lock = threading.Lock()
        self.tab_count = 0
        self.last_tab_closed = None
        self.stopping = threading.Event()
        self.native = native

    def server_close(self):
        self.stopping.set()
        super().server_close()

    def attach_tab(self):
        with self.tab_lock:
            if self.stopping.is_set():
                return False
            self.tab_count += 1
            self.last_tab_closed = None
            return True

    def detach_tab(self):
        with self.tab_lock:
            self.tab_count -= 1
            if not self.tab_count:
                self.last_tab_closed = time.monotonic()

    def serve_session(self):
        while True:
            self.handle_request()
            with self.tab_lock:
                # A reload or a newly opened tab can reconnect during this grace period.
                if self.last_tab_closed is not None and time.monotonic() - self.last_tab_closed >= 3:
                    self.stopping.set()
                    return

    def handle_error(self, request, client_address):
        # Includes failures in the HTTP keep-alive read and finish(), outside do_GET/POST.
        if not client_disconnected(sys.exc_info()[1]):
            super().handle_error(request, client_address)

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    load_config()
    with Server(('127.0.0.1',0),Handler) as server:
        url=f'http://127.0.0.1:{server.server_port}{PREFIX}/'
        print(f'LETZ BEDJ | BETA_V0.7.1 | CPU: {CPU} | Rechen-Worker: {WORKERS}\n{url}',flush=True)
        if not args.no_browser and not open_tab(url): print('Browser konnte nicht automatisch geöffnet werden. URL manuell öffnen.',flush=True)
        try: server.serve_session()
        except KeyboardInterrupt: pass
        finally:
            server.stopping.set()
            for deck in JOBS: cancel(deck)
            POOL.shutdown(wait=True,cancel_futures=True)
if __name__=='__main__': main()
