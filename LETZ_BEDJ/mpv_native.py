"""Small ctypes binding to the stable libmpv client and OpenGL render APIs.

No subprocess, media conversion, persistent media cache or Python frame copies.
The host owns the GL context; command and event handling run on a separate thread.
"""
from __future__ import annotations

import ctypes as C
import ctypes.util
import math
import os
import queue
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = C.c_void_p
I = C.c_int
U = C.c_uint64
WAKE = C.CFUNCTYPE(None, P)
PROC = C.CFUNCTYPE(P, P, C.c_char_p)


class Event(C.Structure):
    _fields_ = [('event_id', I), ('error', I), ('reply_userdata', U), ('data', P)]


class StartFile(C.Structure):
    _fields_ = [('playlist_entry_id', C.c_int64)]


class EndFile(C.Structure):
    _fields_ = [('reason', I), ('error', I), ('playlist_entry_id', C.c_int64),
                ('playlist_insert_id', C.c_int64), ('playlist_insert_num_entries', I)]


class RenderParam(C.Structure):
    _fields_ = [('type', I), ('data', P)]


class GLInit(C.Structure):
    _fields_ = [('get_proc_address', PROC), ('get_proc_address_ctx', P)]


class GLFBO(C.Structure):
    _fields_ = [('fbo', I), ('w', I), ('h', I), ('internal_format', I)]


def params(*pairs):
    return (RenderParam * (len(pairs) + 1))(*(RenderParam(k, C.cast(v, P)) for k, v in pairs), RenderParam(0, None))


def library_candidates(explicit=None):
    if explicit:
        return [str(Path(explicit).expanduser().resolve())]
    candidates = []
    saved = ROOT / 'libmpv_path.txt'
    if saved.is_file():
        try:
            path = saved.read_text(encoding='utf-8').strip()
            if path and Path(path).is_file(): candidates.append(path)
        except OSError:
            pass
    env = os.environ.get('LETZ_LIBMPV')
    if env: candidates.append(env)
    names = ('libmpv-2.dll', 'mpv-2.dll') if os.name == 'nt' else (
        ('libmpv.2.dylib', 'libmpv.dylib') if sys.platform == 'darwin' else ('libmpv.so.2', 'libmpv.so'))
    for directory in (ROOT / 'libmpv', ROOT, ROOT.parent):
        for name in names:
            path = directory / name
            if path.is_file(): candidates.append(str(path))
    found = ctypes.util.find_library('mpv')
    if found: candidates.append(found)
    candidates.extend(names)
    return list(dict.fromkeys(candidates))


class MpvLibrary:
    def __init__(self, explicit=None):
        self.dll_directory = None
        errors = []
        for name in library_candidates(explicit):
            directory = None
            try:
                if os.name == 'nt' and Path(name).is_absolute():
                    directory = os.add_dll_directory(str(Path(name).parent))
                lib = C.CDLL(name)
                lib.mpv_client_api_version.restype = C.c_ulong
                lib.mpv_client_api_version.argtypes = []
                if lib.mpv_client_api_version() >> 16 != 2:
                    raise RuntimeError('libmpv Client API 2 erforderlich.')
                self.lib, self.path, self.dll_directory = lib, name, directory
                self._bind()
                return
            except (OSError, AttributeError, RuntimeError) as exc:
                if directory is not None: directory.close()
                errors.append(f'{name}: {exc}')
        raise RuntimeError('libmpv API 2 nicht verfügbar. Über LIBMPV die passende Bibliothek auswählen. '
                           + (errors[-1] if errors else ''))

    def _bind(self):
        specs = {
            'mpv_create': (P, []), 'mpv_initialize': (I, [P]),
            'mpv_terminate_destroy': (None, [P]), 'mpv_error_string': (C.c_char_p, [I]),
            'mpv_set_option_string': (I, [P, C.c_char_p, C.c_char_p]),
            'mpv_set_property_string': (I, [P, C.c_char_p, C.c_char_p]),
            'mpv_get_property': (I, [P, C.c_char_p, I, P]),
            'mpv_get_property_string': (P, [P, C.c_char_p]), 'mpv_free': (None, [P]),
            'mpv_command': (I, [P, C.POINTER(C.c_char_p)]),
            'mpv_wait_event': (C.POINTER(Event), [P, C.c_double]),
            'mpv_set_wakeup_callback': (None, [P, WAKE, P]),
            'mpv_render_context_create': (I, [C.POINTER(P), P, C.POINTER(RenderParam)]),
            'mpv_render_context_set_update_callback': (None, [P, WAKE, P]),
            'mpv_render_context_update': (U, [P]),
            'mpv_render_context_render': (I, [P, C.POINTER(RenderParam)]),
            'mpv_render_context_free': (None, [P]),
        }
        for name, (restype, argtypes) in specs.items():
            function = getattr(self.lib, name)
            function.restype, function.argtypes = restype, argtypes
            setattr(self, name[4:], function)

    def check(self, code):
        if code < 0:
            raise RuntimeError(self.error_string(code).decode('utf-8', 'replace'))
        return code

    def close(self):
        if self.dll_directory is not None:
            self.dll_directory.close()
            self.dll_directory = None


class MpvCore:
    def __init__(self, library, threads, state_callback, cover_callback):
        self.api = library
        self.handle = library.create()
        if not self.handle: raise RuntimeError('libmpv-Instanz konnte nicht erstellt werden.')
        self.render_context = P()
        self._wake = threading.Event()
        self._queue = queue.Queue()
        self._closing = threading.Event()
        self._worker = None
        self._state_callback, self._cover_callback = state_callback, cover_callback
        self.generation = 0
        self.path = None
        self.entry_id = self.current_entry = None
        self.loaded = False
        self.error = ''
        self._last = None
        self._wake_cb = WAKE(lambda _: self._wake.set())
        try:
            options = {'config':'no', 'terminal':'no', 'input-default-bindings':'no', 'input-vo-keyboard':'no',
                       'osc':'no', 'vo':'libmpv', 'hwdec':'auto', 'hwdec-codecs':'all',
                       'vd-lavc-threads':str(max(1,threads)), 'cache':'no', 'demuxer-cache-wait':'no',
                       'keep-open':'yes', 'pause':'yes', 'idle':'yes', 'audio-display':'no',
                       'video-sync':'audio', 'save-position-on-quit':'no', 'load-scripts':'no',
                       'sub-auto':'no', 'audio-file-auto':'no', 'ytdl':'no'}
            # Qt6 desktop OpenGL on Windows normally has no ANGLE/DX zero-copy interop.
            # Prefer hardware copy-back rather than silently selecting software decode.
            if os.name == 'nt': options['hwdec'] = 'auto-copy'
            for k,v in options.items():
                library.check(library.set_option_string(self.handle,k.encode(),v.encode()))
            library.check(library.initialize(self.handle))
            library.set_wakeup_callback(self.handle,self._wake_cb,None)
        except BaseException:
            library.terminate_destroy(self.handle); self.handle = None
            raise

    def create_renderer(self, get_proc, updated):
        self._proc_cb = PROC(lambda _, name: get_proc(name))
        self._render_cb = WAKE(lambda _: updated())
        init = GLInit(self._proc_cb, None)
        api = C.c_char_p(b'opengl')
        self.api.check(self.api.render_context_create(C.byref(self.render_context), self.handle,
                                                     params((1, api), (2, C.byref(init)))))
        self.api.render_context_set_update_callback(self.render_context, self._render_cb, None)

    def render(self, fbo=0, width=0, height=0, *, skip=False):
        # mpv renders once to an OpenGL FBO shared by all Qt output surfaces.
        # The Qt blitter samples FBO textures with an OpenGL-style bottom-left
        # origin. Request the render target flipped on the Y axis so the final
        # composited image is upright in all Qt surfaces and native player windows.
        self.api.render_context_update(self.render_context)
        if skip:
            enabled=I(1)
            self.api.check(self.api.render_context_render(self.render_context,params((13,C.byref(enabled)))))
        else:
            target = GLFBO(fbo,width,height,0x8058)
            flip_y = I(1)
            self.api.check(self.api.render_context_render(self.render_context,params((3,C.byref(target)), (4,C.byref(flip_y)))))

    def free_renderer(self):
        if self.render_context:
            self.api.render_context_set_update_callback(self.render_context, WAKE(), None)
            self.api.render_context_free(self.render_context)
            self.render_context = P()

    def start(self):
        self._worker = threading.Thread(target=self._run, name='BEDJ-libmpv', daemon=True)
        self._worker.start()

    def submit(self, generation, action, value=None):
        if self._closing.is_set(): return
        self._queue.put((generation, action, value)); self._wake.set()

    def _cmd(self, *args):
        values = [str(x).encode('utf-8') for x in args]
        vector = (C.c_char_p * (len(values)+1))(*values, None)
        self.api.check(self.api.command(self.handle, vector))

    def _set(self, name, value):
        self.api.check(self.api.set_property_string(self.handle, name.encode(), str(value).encode()))

    def _get(self, name, kind, default=None):
        fmt, typ = {'flag':(3,I), 'int':(4,C.c_int64), 'double':(5,C.c_double)}[kind]
        value = typ()
        if self.api.get_property(self.handle, name.encode(), fmt, C.byref(value)) < 0: return default
        return bool(value.value) if kind == 'flag' else value.value

    def _string(self, name):
        value = self.api.get_property_string(self.handle,name.encode())
        if not value: return ''
        try: return C.string_at(value).decode('utf-8','replace')
        finally: self.api.free(value)

    def _events(self):
        while True:
            event = self.api.wait_event(self.handle,0).contents
            if not event.event_id: return
            if event.event_id == 6 and event.data:
                self.current_entry = C.cast(event.data,C.POINTER(StartFile)).contents.playlist_entry_id
            elif event.event_id == 8 and self.path and self.current_entry == self.entry_id:
                self.loaded = True
            elif event.event_id == 7 and event.data:
                end = C.cast(event.data,C.POINTER(EndFile)).contents
                if self.path and end.playlist_entry_id == self.entry_id and end.reason == 4:
                    self.error = self.api.error_string(end.error).decode('utf-8','replace')
                    self.loaded = False
            elif event.event_id == 1:
                self._closing.set(); return

    def _action(self, generation, action, value):
        if action in ('load','unload'):
            if generation < self.generation: return
            self.generation = generation
            self.path = None; self.loaded = False; self.error = ''; self.entry_id = None
            self._publish()
            self._cmd('stop')
            self._events()
            self.current_entry = None
            if action == 'unload': return
            self.path = Path(value)
            self._set('pause','yes'); self._set('volume',100)
            self._cmd('loadfile',str(self.path),'replace')
            self.entry_id = self._get('playlist/0/id','int')
            if self.entry_id is None: raise RuntimeError('libmpv konnte die Medienquelle nicht zuordnen.')
            if self.path.suffix.lower() == '.mp3': self._cover_callback(self.generation, self.path)
        elif generation == self.generation and self.path:
            if action == 'play':
                if self._get('eof-reached','flag',False): self._cmd('seek','0','absolute+exact')
                self._set('pause','no')
            elif action == 'pause': self._set('pause','yes')
            elif action == 'seek': self._cmd('seek',max(0,float(value)),'absolute+exact')
            elif action == 'volume': self._set('volume',max(0,min(100,float(value)*100)))

    def _publish(self):
        has_file = bool(self.path)
        state = {'generation':self.generation,'loaded':self.loaded,'error':self.error,'paused':True,
                 'ended':False,'seeking':False,'position':0.,'duration':None,'width':0,'height':0,'hwdec':''}
        if has_file and not self.error:
            state['paused'] = self._get('pause','flag',True)
            state['seeking'] = self._get('seeking','flag',False)
            if self.loaded:
                state['ended'] = self._get('eof-reached','flag',False)
                state['position'] = self._get('time-pos','double',0.)
                state['duration'] = self._get('duration','double')
                state['width'] = self._get('video-out-params/dw','int',0)
                state['height'] = self._get('video-out-params/dh','int',0)
                if self._get('video-out-params/rotate','int',0) % 180:
                    state['width'],state['height']=state['height'],state['width']
                state['hwdec'] = self._string('hwdec-current')
                state['playing'] = not (state['paused'] or state['ended'] or state['seeking'] or self._get('core-idle','flag',True))
        for key in ('position','duration'):
            if state[key] is not None and not math.isfinite(state[key]): state[key] = None
        if state != self._last:
            self._last = state; self._state_callback(state)

    def _run(self):
        while not self._closing.is_set():
            self._wake.clear()
            self._events()
            # Drain commands in order; coalesce only adjacent volume/seek updates.
            batch=[]
            while True:
                try: item=self._queue.get_nowait()
                except queue.Empty: break
                if batch and item[:2]==batch[-1][:2] and item[1] in ('volume','seek'): batch[-1]=item
                else: batch.append(item)
            for args in batch:
                try: self._action(*args)
                except (RuntimeError, ValueError, OSError) as exc:
                    # Rapid seek while the file is opening must not invalidate the deck.
                    if args[1] != 'seek' or self.loaded: self.error=str(exc)
                self._events()
            self._publish()
            self._wake.wait((.10 if self._last.get('playing') or not self.loaded else .5) if self.path and not self.error else None)

    def stop_worker(self):
        self._closing.set(); self._wake.set()

    def destroy(self):
        self.stop_worker()
        if self._worker is not None: self._worker.join()
        if self.handle:
            self.api.set_wakeup_callback(self.handle, WAKE(), None)
            self.api.terminate_destroy(self.handle); self.handle=None
