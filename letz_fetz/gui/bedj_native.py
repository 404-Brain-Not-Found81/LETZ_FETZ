"""Native libmpv output for BEDJ. HTML supplies controls, not media frames."""
from __future__ import annotations
from .language import tr

import ctypes as C
import json
import math
import os
import threading
from pathlib import Path

from PySide6.QtCore import QObject, QRect, QRectF, Qt, Signal, Slot
from PySide6.QtGui import QImage, QOffscreenSurface, QOpenGLContext, QRegion
from PySide6.QtOpenGL import QOpenGLFramebufferObject, QOpenGLTexture, QOpenGLTextureBlitter
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from LETZ_BEDJ import app
from LETZ_BEDJ.mpv_native import MpvCore, MpvLibrary
from ..config import BEDJ_BADGE
from .widgets import MetalButton


class GLAccess:
    """Resolve GL functions in the *current* native context (WGL on Windows)."""
    def __init__(self):
        self.native = None
        if os.name == 'nt':
            self.native = C.WinDLL('opengl32.dll')
            self.native.wglGetProcAddress.argtypes = [C.c_char_p]
            self.native.wglGetProcAddress.restype = C.c_void_p

    def address(self, name):
        if self.native:
            ptr = self.native.wglGetProcAddress(name)
            if ptr not in (None, 0, 1, 2, 3, C.c_void_p(-1).value): return ptr
            func = getattr(self.native,name.decode('ascii'),None)
            if func is not None: return C.cast(func,C.c_void_p).value
        try:
            ptr = QOpenGLContext.currentContext().getProcAddress(name.decode('ascii'))
            return int(ptr) if ptr else None
        except (TypeError, ValueError, RuntimeError):
            return None

    def function(self, name, result, *args):
        ptr = self.address(name.encode())
        if not ptr: raise RuntimeError(f'OpenGL-Funktion fehlt: {name}')
        factory = C.WINFUNCTYPE if os.name == 'nt' else C.CFUNCTYPE
        return factory(result,*args)(ptr)


class Frame:
    def __init__(self, owner, width, height, image=None):
        self.owner=owner; self.width=width; self.height=height
        self.fbo=None; self.image=None; self.write=None; self.reads={}
        if image is None:
            self.fbo=QOpenGLFramebufferObject(width,height)
            if not self.fbo.isValid(): raise RuntimeError(f'GPU-Framebuffer {width} × {height} konnte nicht erstellt werden.')
        else:
            self.image=QOpenGLTexture(image)
            if not self.image.isCreated(): raise RuntimeError('Titelbild konnte nicht als GPU-Textur erzeugt werden.')

    @property
    def texture(self): return self.fbo.texture() if self.fbo else self.image.textureId()

    def before_write(self):
        o=self.owner
        for fence in self.reads.values():
            o.wait_sync(fence); o.delete_sync(fence)
        self.reads.clear()
        if self.write: o.delete_sync(self.write); self.write=None

    def after_write(self): self.write=self.owner.fence()

    def before_read(self):
        if self.write: self.owner.wait_sync(self.write)

    def after_read(self, surface):
        fence=self.owner.fence()
        previous=self.reads.pop(id(surface),None)
        if previous: self.owner.delete_sync(previous)
        if fence: self.reads[id(surface)]=fence

    def close(self):
        self.before_write()
        if self.image: self.image.destroy(); self.image=None
        self.fbo=None


class NativeSurface(QOpenGLWidget):
    """GPU blit only. Multiple windows never decode or receive separate media."""
    def __init__(self, engine, source, parent=None):
        super().__init__(parent)
        self.engine=engine; self.source=source; self.blitter=None
        self.setMinimumSize(1,1)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents,True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        engine.surfaces.add(self)

    def initializeGL(self):
        if not QOpenGLContext.areSharing(self.context(), self.engine.context):
            self.engine.report_error('OpenGL-Kontexte teilen keine GPU-Texturen. Videotreiber/Qt prüfen.')
            return
        self.blitter=QOpenGLTextureBlitter()
        if not self.blitter.create():
            self.blitter=None; self.engine.report_error('GPU-Videodarstellung konnte nicht initialisiert werden.')
        self.context().aboutToBeDestroyed.connect(self.cleanup)

    def paintGL(self):
        gl=self.context().functions(); gl.glClearColor(0,0,0,1); gl.glClear(0x4000)
        if self.blitter is None or self.engine.closed: return
        width=max(1,round(self.width()*self.devicePixelRatioF()))
        height=max(1,round(self.height()*self.devicePixelRatioF()))
        gl.glViewport(0,0,width,height)
        viewport=QRect(0,0,width,height)
        layers=self.engine.layers(self.source)
        if not layers: return
        gl.glEnable(0x0BE2); gl.glBlendFunc(0x0302,1) # additive, complementary alpha
        self.blitter.bind()
        try:
            for frame,alpha in layers:
                if alpha<=0: continue
                frame.before_read()
                factor=min(width/frame.width,height/frame.height)
                w,h=frame.width*factor,frame.height*factor
                target=QOpenGLTextureBlitter.targetTransform(QRectF((width-w)/2,(height-h)/2,w,h),viewport)
                self.blitter.setOpacity(alpha)
                self.blitter.blit(frame.texture,target,QOpenGLTextureBlitter.Origin.OriginBottomLeft if frame.fbo else QOpenGLTextureBlitter.Origin.OriginTopLeft)
                frame.after_read(self)
        finally:
            self.blitter.release(); gl.glDisable(0x0BE2)

    def resizeGL(self,width,height):
        self.engine.request_surface(self.source)

    def showEvent(self,event):
        super().showEvent(event); self.engine.request_surface(self.source)

    def cleanup(self):
        if self.blitter is not None:
            self.makeCurrent(); self.blitter.destroy(); self.blitter=None; self.doneCurrent()

    def detach(self):
        self.engine.surfaces.discard(self)
        self.hide(); self.cleanup()


class NativePlayerWindow(QWidget):
    def __init__(self, engine, pip, parent):
        super().__init__(parent, Qt.WindowType.Window | (Qt.WindowType.WindowStaysOnTopHint if pip else Qt.WindowType.Widget))
        self.engine=engine
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle(f'LETZ BEDJ · {BEDJ_BADGE} · '+(tr('Bild in Bild') if pip else 'Tab-Player'))
        self.setStyleSheet('background:#101114;color:#eee;')
        layout=QVBoxLayout(self); layout.setContentsMargins(5,5,5,5); layout.setSpacing(5)
        self.surface=NativeSurface(engine,'program',self); layout.addWidget(self.surface,1)
        self.empty=QLabel(tr('Kein Video aktiv'),self); self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.insertWidget(0,self.empty,1)
        controls=QHBoxLayout(); layout.addLayout(controls)
        badge=QLabel(BEDJ_BADGE); badge.setStyleSheet('color:#ffb677;background:#3d2517;border:1px solid #ff781f;padding:5px 9px;'); controls.addWidget(badge)
        self.label=QLabel('LIVE-VIDEO'); self.label.setWordWrap(True); controls.addWidget(self.label,1)
        self.full=MetalButton(tr('VOLLBILD'),'fullscreen',height=34); self.full.clicked.connect(self.toggle_fullscreen); controls.addWidget(self.full)
        close=MetalButton(tr('SCHLIESSEN'),'close',height=34); close.clicked.connect(self.close); controls.addWidget(close)
        self.resize(640 if pip else 800,400 if pip else 500)
        self.refresh()

    def refresh(self):
        active=bool(self.engine.program)
        self.empty.setVisible(not active); self.surface.setVisible(active)
        self.label.setText(self.engine.label)
        if active: self.surface.update()

    def toggle_fullscreen(self):
        if self.isFullScreen(): self.showNormal()
        else: self.showFullScreen()

    def closeEvent(self,event):
        self.surface.detach(); super().closeEvent(event)


class NativeBedj(QObject):
    stateChanged=Signal(str,str)
    availabilityChanged=Signal(str)
    _state=Signal(str,object)
    _cover=Signal(str,int,object)
    _frame=Signal(str)
    _error=Signal(str)

    def __init__(self,page,view):
        super().__init__(page)
        self.page=page; self.view=view; self.closed=False; self.library=None; self.context=None; self.offscreen=None
        self.cores={}; self.states={}; self.generations={'A':0,'B':0}; self.frames={}; self.covers={}; self.media_types={}
        self.surfaces=set(); self.overlays={}; self.windows={}; self.program=[]; self.label='LIVE-VIDEO'; self.failure=''
        self._pending=set(); self._last_error=None; self._lock=threading.Lock(); self.gl=GLAccess(); self._sync=None
        self._state.connect(self.accept_state,Qt.ConnectionType.QueuedConnection)
        self._cover.connect(self.accept_cover,Qt.ConnectionType.QueuedConnection)
        self._frame.connect(self.render_frame,Qt.ConnectionType.QueuedConnection)
        self._error.connect(self.report_error,Qt.ConnectionType.QueuedConnection)

    def initialize(self,explicit=None):
        if self.library: return True
        try:
            self.library=MpvLibrary(explicit)
            share=QOpenGLContext.globalShareContext()
            if share is None: raise RuntimeError('Gemeinsamer Qt-OpenGL-Kontext fehlt.')
            self.context=QOpenGLContext(self); self.context.setFormat(share.format()); self.context.setShareContext(share)
            if not self.context.create(): raise RuntimeError('OpenGL-Kontext konnte nicht erstellt werden.')
            self.offscreen=QOffscreenSurface(); self.offscreen.setFormat(self.context.format()); self.offscreen.create()
            self.make_current()
            limit=C.c_int(); self.gl.function('glGetIntegerv',None,C.c_uint,C.POINTER(C.c_int))(0x0D33,C.byref(limit))
            self.max_texture=limit.value
            if self.max_texture<=0: raise RuntimeError('GPU-Texturgrenze konnte nicht ermittelt werden.')
            self.flush=self.gl.function('glFlush',None); self.finish=self.gl.function('glFinish',None)
            version=self.context.format().version()
            if version>=(3,2) or self.context.hasExtension(b'GL_ARB_sync'):
                try:
                    self._sync=(self.gl.function('glFenceSync',C.c_void_p,C.c_uint,C.c_uint),
                                self.gl.function('glWaitSync',None,C.c_void_p,C.c_uint,C.c_uint64),
                                self.gl.function('glDeleteSync',None,C.c_void_p))
                except RuntimeError: self._sync=None
            for deck in ('A','B'):
                core=MpvCore(self.library,app.DECK_THREADS[deck],lambda s,d=deck:self._state.emit(d,s),
                             lambda g,p,d=deck:self.read_cover(d,g,p))
                self.cores[deck]=core
                core.create_renderer(self.gl.address,lambda d=deck:self.request_frame(d))
            self.context.doneCurrent()
            for core in self.cores.values(): core.start()
            self.failure=''; self._last_error=None; self.availabilityChanged.emit(''); return True
        except (OSError,AttributeError,RuntimeError,TypeError,ValueError) as exc:
            self.release_engine()
            self.failure=str(exc); self.availabilityChanged.emit(self.failure); return False

    def make_current(self):
        if not self.context.makeCurrent(self.offscreen): raise RuntimeError('Qt-OpenGL-Kontext nicht verfügbar.')

    def fence(self):
        if self._sync:
            # Resolve once; shared sync objects are valid in all contexts of the group.
            f=self._sync[0](0x9117,0); self.flush()
            if f: return f
        self.finish(); return None

    def wait_sync(self,f):
        if f and self._sync: self._sync[1](f,0,0xffffffffffffffff)

    def delete_sync(self,f):
        if f and self._sync: self._sync[2](f)

    def report_error(self,message):
        if not self.closed and self._last_error!=message:
            self._last_error=message; self.page.notice.setText(f'LETZ BEDJ: {message}'); self.page.notice.show()

    @Slot(result=str)
    def availability(self): return self.failure if not self.library else ''

    @Slot(str,int,str,str,result=str)
    def command(self,deck,generation,action,payload):
        if self.closed or deck not in ('A','B'): return tr('Ungültiges Deck.')
        if not self.library: return self.failure or tr('libmpv nicht verfügbar.')
        try:
            data=json.loads(payload)
            if action=='load':
                path=app.authorized_path({'path':[data['path']],'key':[data['key']]})
                if generation<self.generations[deck]: return 'Veraltete Medienquelle.'
                self.generations[deck]=generation; self.media_types[deck]=path.suffix.lower()[1:]
                self.states.pop(deck,None); self.drop_frames(deck)
                self.cores[deck].submit(generation,action,str(path)); return ''
            if action=='unload':
                if generation<self.generations[deck]: return ''
                self.generations[deck]=generation; self.media_types.pop(deck,None); self.states.pop(deck,None); self.drop_frames(deck)
            elif action not in ('play','pause','seek','volume') or generation!=self.generations[deck]: return 'Ungültiger Medienbefehl.'
            if action in ('seek','volume') and (not isinstance(data,(float,int)) or not math.isfinite(data)): return 'Ungültiger Zahlenwert.'
            self.cores[deck].submit(generation,action,data); return ''
        except (OSError,ValueError,TypeError,KeyError,RuntimeError,PermissionError) as exc: return str(exc)

    def read_cover(self,deck,generation,path):
        def extract():
            try:
                data,_=app.artwork(path)
                if not self.closed: self._cover.emit(deck,generation,data)
            except (OSError,ValueError,RuntimeError): pass
        if not self.closed: app.POOL.submit(extract)

    @Slot(str,int,object)
    def accept_cover(self,deck,generation,data):
        if self.closed or not self.library or generation!=self.generations[deck] or self.media_types.get(deck)!='mp3': return
        image=QImage.fromData(data)
        if image.isNull(): return
        try:
            self.make_current()
            old=self.covers.pop(deck,None)
            if old: old.close()
            if max(image.width(),image.height())>self.max_texture:
                image=image.scaled(self.max_texture,self.max_texture,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
            frame=Frame(self,image.width(),image.height(),image); frame.after_write(); self.covers[deck]=frame
        except RuntimeError as exc: self.report_error(str(exc))
        finally: self.context.doneCurrent()
        self.repaint_surfaces()

    @Slot(str,object)
    def accept_state(self,deck,state):
        if self.closed or not self.library or state['generation']!=self.generations[deck]: return
        previous=self.states.get(deck,{})
        self.states[deck]=state
        self.stateChanged.emit(deck,json.dumps(state,allow_nan=False))
        if (state['width'],state['height'])!=(previous.get('width'),previous.get('height')): self.request_frame(deck)

    def request_surface(self,source):
        if source=='program':
            for deck,_ in self.program: self.request_frame(deck)
        else: self.request_frame(source)

    def request_frame(self,deck):
        if self.closed: return
        with self._lock:
            if deck in self._pending: return
            self._pending.add(deck)
        self._frame.emit(deck)

    @Slot(str)
    def render_frame(self,deck):
        with self._lock: self._pending.discard(deck)
        if self.closed or not self.library or deck not in self.cores: return
        core=self.cores[deck]; state=self.states.get(deck,{})
        try:
            self.make_current()
            w,h=max(16,state.get('width',0)),max(16,state.get('height',0))
            outputs=[s for s in self.surfaces if s.isVisible() and
                     (s.source==deck or s.source=='program' and any(d==deck for d,_ in self.program))]
            if not outputs or self.media_types.get(deck)!='mp4':
                core.render(skip=True); return
            # Decode the original at its original resolution. Render only as many
            # pixels as the largest currently visible physical output can display.
            # A fullscreen 4K/8K output can therefore request a 4K/8K texture.
            needed=max(min(s.width()*s.devicePixelRatioF()/w,s.height()*s.devicePixelRatioF()/h) for s in outputs)
            ratio=min(1.,needed,self.max_texture/max(w,h)); w,h=max(1,round(w*ratio)),max(1,round(h*ratio))
            frame=self.frames.get(deck)
            if frame and (frame.width,frame.height)!=(w,h): frame.close(); self.frames.pop(deck); frame=None
            if frame is None: frame=self.frames[deck]=Frame(self,w,h)
            frame.before_write(); core.render(frame.fbo.handle(),w,h); frame.after_write()
        except (RuntimeError,TypeError,ValueError) as exc: self.report_error(str(exc))
        finally: self.context.doneCurrent()
        self.repaint_surfaces(deck)

    def drop_frames(self,deck):
        if not self.context: return
        self.make_current()
        try:
            for store in (self.frames,self.covers):
                item=store.pop(deck,None)
                if item: item.close()
        finally: self.context.doneCurrent()
        self.repaint_surfaces()

    def layers(self,source):
        wanted=self.program if source=='program' else [(source,1.)]
        layers=[]
        for deck,alpha in wanted:
            if self.media_types.get(deck)=='mp3': frame=self.covers.get(deck)
            elif self.states.get(deck,{}).get('loaded'): frame=self.frames.get(deck)
            else: frame=None
            if frame: layers.append((frame,alpha))
        return layers

    def repaint_surfaces(self,deck=None):
        for surface in tuple(self.surfaces):
            if surface.isVisible() and (deck is None or surface.source==deck or surface.source=='program' and any(d==deck for d,_ in self.program)): surface.update()

    @Slot(str,str)
    def setProgram(self,encoded,label):
        if self.closed: return
        try:
            layers=json.loads(encoded)
            if len(layers)>2 or any(d not in ('A','B') or not isinstance(a,(int,float)) or not math.isfinite(a) for d,a in layers): return
            next_layers=[(d,max(0.,min(1.,a))) for d,a in layers]
        except (TypeError,ValueError): return
        if next_layers==self.program and label==self.label: return
        membership={d for d,_ in self.program}!={d for d,_ in next_layers}
        self.program=next_layers; self.label=label
        for win in tuple(self.windows.values()): win.refresh()
        self.repaint_surfaces()
        if membership: self.request_surface('program')

    @Slot(str)
    def geometry(self,encoded):
        if self.closed or not self.library: return
        try: rects=json.loads(encoded)
        except ValueError: return
        for key in ('A','B','program'):
            spec=rects.get(key); surface=self.overlays.get(key)
            if not spec or not self.view.isVisible():
                if surface: surface.hide()
                continue
            try:
                x,y,w,h=[int(round(float(spec[k])*self.view.zoomFactor())) for k in ('x','y','w','h')]
                if w<1 or h<1: raise ValueError()
            except (KeyError,TypeError,ValueError,OverflowError): continue
            full=QRect(x,y,w,h); clipped=full.intersected(self.view.rect())
            if clipped.isEmpty():
                if surface: surface.hide()
                continue
            if surface is None:
                surface=self.overlays[key]=NativeSurface(self,key,self.view)
            surface.setGeometry(full)
            local=clipped.translated(-x,-y)
            region=QRegion(QRect(0,0,w,h),QRegion.RegionType.Ellipse) if key!='program' else QRegion(QRect(0,0,w,h))
            surface.setMask(region.intersected(QRegion(local)))
            if not surface.isVisible(): surface.show(); self.request_surface(key)
            surface.raise_(); surface.update()

    @Slot(str)
    def openPlayer(self,kind):
        if not self.library: self.report_error(self.failure or 'libmpv fehlt.'); return
        if kind not in ('pip','tab'): return
        win=self.windows.get(kind)
        if win:
            win.show(); win.raise_(); win.activateWindow(); return
        win=NativePlayerWindow(self,kind=='pip',self.page)
        self.windows[kind]=win
        win.destroyed.connect(lambda *_:self.windows.pop(kind,None))
        win.show()

    def release_engine(self):
        for core in self.cores.values(): core.stop_worker()
        if self.context and self.offscreen and self.context.makeCurrent(self.offscreen):
            try:
                for core in self.cores.values(): core.free_renderer()
                for frame in (*self.frames.values(),*self.covers.values()): frame.close()
                self.frames.clear(); self.covers.clear()
            finally: self.context.doneCurrent()
        for core in self.cores.values(): core.destroy()
        self.cores.clear(); self.states.clear()
        if self.library: self.library.close(); self.library=None
        if self.offscreen: self.offscreen.destroy(); self.offscreen=None
        if self.context: self.context.deleteLater(); self.context=None
        self._sync=None
        with self._lock: self._pending.clear()

    def close(self):
        if self.closed: return
        self.closed=True
        for win in tuple(self.windows.values()): win.close()
        for surface in tuple(self.surfaces): surface.detach()
        self.overlays.clear(); self.windows.clear()
        self.release_engine()
