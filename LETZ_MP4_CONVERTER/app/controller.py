import os
import threading
from collections import deque
from bisect import bisect_left
from itertools import groupby
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

from .trimmer import Trimmer
from .media import BUDGET, CPU, Tools, convert, import_tools, inspect, ensure_output


class Controller:
    def __init__(self, base):
        self.base = Path(base)
        self.tools_dir = self.base / 'tools' / 'ffmpeg'
        self.placeholder = self.base / 'assets' / 'placeholder.png'
        self.lock = threading.RLock()
        self.pool = ThreadPoolExecutor(max_workers=BUDGET, thread_name_prefix='LETZ')
        self.jobs = []
        self.revision = 0
        self.reset_revision = 0
        self.next_id = 1
        self.output_dir = None
        self.limit = BUDGET
        self.active = 0
        self.allocated = 0
        self.waiting = deque()
        self.busy = False
        self.tools = None
        self.notice = 'FFmpeg-Ordner mit allen drei Programmen auswählen.'
        self.closed = False
        self.trimmer = Trimmer(self)
        if self.tools_dir.exists() and any(self.tools_dir.iterdir()):
            self.busy = True
            self.notice = 'Vorhandenes FFmpeg wird geprüft …'
            self.pool.submit(self._validate_existing)

    def _validate_existing(self):
        try:
            tools = Tools(self.tools_dir).validate()
            with self.lock:
                self.tools = tools
                self.notice = 'FFmpeg ist einsatzbereit.'
        except Exception as e:
            with self.lock:
                self.notice = f'FFmpeg erneut importieren: {e}'
        finally:
            with self.lock:
                self.busy = False

    def _change(self, job, **fields):
        # UI-only revision: no cached calculations or lookup index.
        job.update(fields)
        self.revision += 1
        job['revision'] = self.revision

    def state(self, since=None):
        with self.lock:
            if since is None or since < 0 or since > self.revision:
                since = -1
            total = done = failed = analyzing = queued = ready = 0
            reset = since < self.reset_revision or since < 0
            if reset:
                since = -1
            changes = []
            for j in self.jobs:
                status = j['status']
                done += j['output'] is not None
                if j['input_visible']:
                    total += 1
                    failed += status in ('failed', 'invalid')
                    analyzing += status == 'analyzing'
                    queued += status == 'queued'
                    ready += status in ('ready', 'failed', 'invalid')
                if j['revision'] > since:
                    changes.append(self.public(j))
            return {'cpu': CPU, 'budget': BUDGET, 'limit': self.limit, 'max_limit': BUDGET, 'effective_max': BUDGET,
                    'tools_ready': self.tools is not None, 'busy': self.busy, 'notice': self.notice,
                    'active': self.active, 'output_dir': str(self.output_dir) if self.output_dir else None,
                    'revision': self.revision, 'reset': reset, 'total': total, 'done': done, 'failed': failed,
                    'analyzing': analyzing, 'queued': queued, 'ready': ready, 'jobs': changes, 'trim': self.trimmer.public(), 'trim_previewing': self.trimmer.previewing}

    @staticmethod
    def public(j):
        return {'id': j['id'], 'input_visible': j['input_visible'], 'name': j['path'].name, 'path': str(j['path']), 'title': j['title'],
                'status': j['status'], 'progress': j['progress'], 'duration': j['duration'],
                'cover': j['preview'] is not None, 'error': j['error'],
                'output': str(j['output']) if j['output'] else None,
                'output_title': j.get('output_title', j['title']),
                'output_cover': j.get('output_preview') is not None, 'revision': j['revision'],
                'cover_revision': j.get('cover_revision', 0)}

    def artwork(self, ident, output=False):
        with self.lock:
            # IDs increase monotonically; search the existing sorted list directly.
            # No separate media index or reused ID after list clearing.
            if not ident.isascii() or not ident.isdecimal() or len(ident) > 15:
                return None
            position = bisect_left(self.jobs, int(ident), key=lambda j: int(j['id']))
            if not 0 <= position < len(self.jobs):
                return None
            j = self.jobs[position]
            if j['id'] != ident or (output and j['output'] is None) or (not output and not j['input_visible']):
                return None
            return j.get('output_preview' if output else 'preview')

    def begin_import(self, directory):
        with self.lock:
            if self.closed or self.busy or self.active or any(j['status'] in ('queued', 'analyzing') for j in self.jobs):
                raise RuntimeError('Bitte laufende Arbeiten zuerst abschließen.')
            self.busy = True
            self.notice = 'FFmpeg wird importiert und geprüft …'
            self.pool.submit(self._import, directory)

    def _import(self, directory):
        try:
            tools = import_tools(directory, self.tools_dir)
            with self.lock:
                self.tools = tools
                self.notice = 'Alle drei FFmpeg-Programme erfolgreich importiert.'
        except Exception as e:
            with self.lock:
                self.notice = f'Import fehlgeschlagen: {e}'
        finally:
            with self.lock:
                self.busy = False

    def add(self, paths, folder=False):
        with self.lock:
            if not self.tools:
                raise RuntimeError('Zuerst FFmpeg importieren.')
            if self.closed or self.busy or self.active or any(j['status'] in ('queued', 'analyzing') for j in self.jobs):
                raise RuntimeError('Bitte laufende Arbeiten zuerst abschließen.')
            self.busy = True
            self.notice = 'MP4-Dateien werden gesucht und analysiert …'
        # Discovery outside worker pool prevents a nested-pool deadlock with one CPU worker.
        threading.Thread(target=self._discover, args=(paths, folder), daemon=True).start()

    def _discover(self, paths, folder):
        try:
            selected_root = Path(paths[0]).resolve() if folder else None
            if folder:
                def scan():
                    for root, dirs, names in os.walk(selected_root):
                        # Ignore our own work areas, including interrupted fallback aliases.
                        dirs[:] = [d for d in dirs if d.lower() != 'letz_mp3_konvertiert'
                                   and not d.lower().startswith('.letz-input-')]
                        for name in names:
                            if name.lower().endswith('.mp4'):
                                yield Path(root) / name
                paths = scan()
            selected = []
            for path in paths:
                p = Path(path).resolve()
                if p.is_file() and p.suffix.lower() == '.mp4':
                    selected.append(p)
            # No persistent path index; sorting/merge outside the controller lock.
            with self.lock:
                if self.closed:
                    return
                existing = [(j['path'], False) for j in self.jobs if j['input_visible']]
            combined = sorted(existing + [(p, True) for p in selected], key=lambda item: (item[0], item[1]))
            new = []
            for path, group in groupby(combined, key=lambda item: item[0]):
                if not next(group)[1]:
                    continue
                new.append({'path': path, 'title': path.stem, 'duration': 0,
                            'status': 'analyzing', 'progress': 0, 'preview': None, 'error': '', 'output': None, 'input_visible': True})
            with self.lock:
                if self.closed:
                    return
                for j in new:
                    j['id'] = str(self.next_id)
                    self.next_id += 1
                    self._change(j)
                self.jobs.extend(new)
                if new and self.output_dir is None:
                    self.output_dir = (selected_root or selected[0].parent) / 'LETZ_MP3_KONVERTIERT'
                self.notice = f'{len(new)} neue MP4-Datei(en) hinzugefügt.'
                tools = self.tools
            pending = set()
            for j in new:
                with self.lock:
                    if self.closed:
                        break
                    pending.add(self.pool.submit(self._inspect, j, tools))
                if len(pending) >= BUDGET * 2:
                    _, pending = wait(pending, return_when=FIRST_COMPLETED)
        except Exception as e:
            with self.lock:
                self.notice = f'Dateiauswahl fehlgeschlagen: {e}'
        finally:
            with self.lock:
                self.busy = False

    def _inspect(self, j, tools):
        try:
            info = inspect(tools, j['path'])
            with self.lock:
                self._change(j, title=info['title'], duration=info['duration'], preview=info['preview'], status='ready', cover_revision=self.revision+1)
        except Exception as e:
            with self.lock:
                self._change(j, status='invalid', error=str(e))

    def clear_inputs(self):
        with self.lock:
            if self.busy or self.active or self.waiting or any(j['status'] in ('queued', 'analyzing', 'converting') for j in self.jobs):
                raise RuntimeError('MP4-Warteschlange kann erst nach Abschluss laufender Arbeiten geleert werden.')
            count = 0
            retained = []
            for j in self.jobs:
                count += j['input_visible']
                if j['output'] is not None:
                    j['input_visible'] = False
                    j['preview'] = None
                    retained.append(j)
            self.jobs = retained
            if count:
                self.revision += 1
                self.reset_revision = self.revision
            self.notice = f'MP4-Warteschlange geleert ({count}). Originaldateien bleiben erhalten.'

    def clear_outputs(self):
        with self.lock:
            count = 0
            retained = []
            for j in self.jobs:
                if j['output'] is not None:
                    count += 1
                    j['output'] = None
                    j.pop('output_preview', None)
                if j['input_visible']:
                    retained.append(j)
            self.jobs = retained
            if count:
                self.revision += 1
                self.reset_revision = self.revision
            self.notice = f'MP3-Liste geleert ({count}). Gespeicherte MP3-Dateien bleiben erhalten.'

    def set_limit(self, value):
        if type(value) is not int or value != BUDGET:
            raise RuntimeError('Parallelität wird automatisch auf Threads minus 1 festgelegt.')
        with self.lock:
            self.limit = value
            self._dispatch()

    def start(self):
        with self.lock:
            if self.closed or not self.tools or self.busy or any(j['status'] == 'analyzing' for j in self.jobs):
                raise RuntimeError('Warten, bis FFmpeg und Dateianalyse bereit sind.')
            candidates = [j for j in self.jobs if j['input_visible'] and j['status'] in ('ready', 'failed', 'invalid')]
            if not candidates:
                return
            ensure_output(self.output_dir)
            count = 0
            for j in candidates:
                self._change(j, status='queued', progress=0, error='')
                self.waiting.append(j)
                count += 1
            self.notice = f'{count} Datei(en) zur Konvertierung eingeplant.'
            self._dispatch()

    def _dispatch(self):
        if self.closed:
            return
        while self.active < self.limit and self.waiting and self.allocated < BUDGET:
            j = self.waiting.popleft()
            # MP3 encoding is serial; one worker slot per process leaves room
            # for additional jobs immediately when the user raises the limit.
            threads = 1
            self._change(j, status='converting')
            self.active += 1
            self.allocated += threads
            self.pool.submit(self._convert, j, self.tools, threads)

    def _convert(self, j, tools, threads):
        def update(pct):
            with self.lock:
                value = 0.0 if pct == 0.0 else max(j['progress'], round(pct, 1))
                if value != j['progress']:
                    self._change(j, progress=value)
        try:
            output, title, output_preview = convert(tools, j['path'], self.placeholder, threads, update, self.output_dir)
            result = dict(status='done', progress=100, output=output, output_title=title, output_preview=output_preview,
                          title=title, preview=output_preview)
        except Exception as e:
            result = dict(status='failed', error=str(e))
        with self.lock:
            if result['status'] == 'done' and j['preview'] != result['preview']:
                result['cover_revision'] = self.revision + 1
            self._change(j, **result)
            self.allocated -= threads
            self.active -= 1
            self._dispatch()
            if not self.active and not self.waiting:
                self.notice = 'Konvertierung abgeschlossen. Ergebnisse und eventuelle Fehler stehen in der Dateiliste.'

    def close(self):
        with self.lock:
            self.closed = True
        self.pool.shutdown(wait=True, cancel_futures=True)
