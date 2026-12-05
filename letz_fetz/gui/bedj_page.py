"""Embedded BEDJ controls with native libmpv media output."""
from .language import tr
from concurrent.futures import Future
from threading import Lock
from pathlib import Path
from PySide6.QtCore import QFile, QIODevice, QUrl, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from ..config import BEDJ_BADGE
from .theme import Col, font
from .widgets import MetalButton, Plate


class BedjPage(QWidget):
    back = Signal()
    dialog_requested = Signal(str, object)
    drop_imported = Signal(object, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = self.view = self.profile = self.interceptor = None
        self.native = self.channel = None
        self._closed = False
        self._dialog_guard = Lock()
        self.dialog_requested.connect(self._select)
        self.drop_imported.connect(self._finish_drop)
        self._drop_busy = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        top = Plate(); top.setFixedHeight(66)
        bar = QHBoxLayout(top); bar.setContentsMargins(18, 12, 18, 14)
        menu = MetalButton(tr('MENÜ'), 'back', height=38)
        menu.clicked.connect(self.back.emit)
        bar.addWidget(menu)
        title = QLabel('LETZ_BEDJ'); title.setFont(font(22))
        title.setStyleSheet(f'color: {Col.ORANGE.name()}; background: transparent;')
        bar.addWidget(title, 1)
        self.ffmpeg_button = MetalButton(tr('FFmpeg-Ordner'), 'folder', height=38)
        self.ffmpeg_button.clicked.connect(self._select_ffmpeg)
        bar.addWidget(self.ffmpeg_button)
        self.mpv_button = MetalButton('LIBMPV', 'folder', height=38)
        self.mpv_button.clicked.connect(self._select_mpv)
        bar.addWidget(self.mpv_button)
        badge = QLabel(BEDJ_BADGE); badge.setFont(font(13))
        badge.setStyleSheet('color:#ffb677;background:#3d2517;border:1px solid #ff781f;padding:5px 9px;')
        bar.addWidget(badge)
        layout.addWidget(top)
        self.notice = QLabel(); self.notice.setWordWrap(True); self.notice.hide()
        layout.addWidget(self.notice)
        try:
            self._initialize(layout)
        except (ImportError, OSError, RuntimeError) as exc:
            self.shutdown()
            self.notice.setText(('LETZ BEDJ ' + f'{BEDJ_BADGE}' + tr(' konnte nicht gestartet werden.\n') + f'{exc}'))
            self.notice.show()

    def _initialize(self, layout):
        from PySide6.QtWebEngineCore import (QWebEnginePage, QWebEngineProfile, QWebEngineSettings, QWebEngineUrlRequestInterceptor, QWebEngineScript)
        from PySide6.QtWebEngineWidgets import QWebEngineView
        from PySide6.QtWebChannel import QWebChannel
        from LETZ_BEDJ.session import BedjSession
        from .bedj_native import NativeBedj
        self.session = BedjSession(self._dialog)
        origin = QUrl(self.session.url)

        def allowed(url):
            return (url.scheme() == 'http' and url.host() == origin.host() and url.port() == origin.port()
                    and url.path().startswith(origin.path()))

        class LocalOnly(QWebEngineUrlRequestInterceptor):
            def interceptRequest(self, info):
                url = info.requestUrl()
                if not allowed(url) and url.scheme() not in ('data', 'about'):
                    info.block(True)

        class LocalPage(QWebEnginePage):
            def acceptNavigationRequest(self, url, kind, is_main_frame):
                return allowed(url) or url.toString() == 'about:blank'

            def createWindow(self, kind):
                # Player windows are native Qt windows, not Chromium popups.
                return None

        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.interceptor = LocalOnly(self.profile)
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.profile.downloadRequested.connect(lambda request: request.cancel())
        self.view = QWebEngineView(self)
        page = LocalPage(self.profile, self.view)
        self._configure(page, QWebEngineSettings)
        self.view.setPage(page)
        from .web_locale import configure_web_locale
        configure_web_locale(page, self.session.server)
        from .file_drop import FileDrop
        self._file_drop = FileDrop(self.view, (".mp3", ".mp4"), self._drop_media, lambda: not self._closed and not self._drop_busy)
        self.native = NativeBedj(self,self.view)
        self.channel = QWebChannel(page)
        self.channel.registerObject('bedj', self.native)
        page.setWebChannel(self.channel)
        script_file = QFile(':/qtwebchannel/qwebchannel.js')
        if not script_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise RuntimeError(tr('Qt-WebChannel-JavaScript-Ressource fehlt.'))
        script = QWebEngineScript()
        script.setName('BEDJ-QWebChannel')
        script.setSourceCode(bytes(script_file.readAll()).decode('utf-8'))
        script_file.close()
        script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
        script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld.value)
        script.setRunsOnSubFrames(False)
        page.scripts().insert(script)
        self.native.availabilityChanged.connect(self._mpv_status)
        self.native.initialize()
        self.view.loadFinished.connect(self._loaded)
        layout.addWidget(self.view, 1)
        self.view.load(QUrl(self.session.url + '?embedded=1'))

    def _select_ffmpeg(self):
        if self.view is not None:
            self.view.page().runJavaScript("document.getElementById('ffmpeg')?.click()")

    def _drop_media(self, paths, point):
        self._drop_busy = True
        def target(result):
            if self._closed or not result:
                self._drop_busy = False
                return
            from threading import Thread
            from LETZ_BEDJ.app import import_paths
            def load():
                try:
                    self.drop_imported.emit(import_paths('files', paths), result)
                except Exception as exc:
                    self.drop_imported.emit([], str(exc))
            Thread(target=load, daemon=True).start()
        zoom = self.view.zoomFactor()
        self.view.page().runJavaScript(f"JSON.stringify(window.letzDropTarget?.({point.x()/zoom}, {point.y()/zoom}))", 0, target)

    @Slot(object, object)
    def _finish_drop(self, records, target):
        import json
        self._drop_busy = False
        if self._closed or self.view is None:
            return
        try:
            dest = json.loads(target)
        except (ValueError, TypeError):
            self.notice.setText(str(target)); self.notice.show(); return
        self.view.page().runJavaScript("window.letzImportDropped?.(" + json.dumps(records, ensure_ascii=True) + "," + json.dumps(dest) + ")")

    @staticmethod
    def _configure(page, settings_type):
        page.setBackgroundColor(Col.BG0)
        settings = page.settings()
        for name, value in (('LocalStorageEnabled', False), ('JavascriptCanOpenWindows', False),
                            ('FullScreenSupportEnabled', True), ('PlaybackRequiresUserGesture', False)):
            settings.setAttribute(getattr(settings_type.WebAttribute, name), value)

    @Slot(bool)
    def _loaded(self, ok):
        if not self._closed and not ok:
            self.notice.setText(tr('BEDJ-Oberfläche konnte nicht geladen werden. LETZ_FETZ neu starten.'))
            self.notice.show()
        elif ok and not self._closed:
            self._mpv_status(self.native.availability() if self.native else tr('libmpv nicht verfügbar.'))

    @Slot(str)
    def _mpv_status(self, error):
        if error:
            self.notice.setText(tr('Native Wiedergabe nicht verfügbar: ')+error+tr('\nLIBMPV: passende libmpv-2.dll auswählen. Hinweise in der README.md.'))
            self.notice.show()
            self.mpv_button.setEnabled(True)
        else:
            self.notice.hide()
            self.mpv_button.setEnabled(False)
            self.mpv_button.setToolTip(tr('libmpv ist geladen; GPU-Dekodierung wird automatisch gewählt.'))

    @Slot()
    def _select_mpv(self):
        if self.native is None or self.native.library: return
        path,_=QFileDialog.getOpenFileName(self,tr('libmpv-Bibliothek auswählen'),'',tr('libmpv (*.dll *.so *.so.2 *.dylib);;Alle Dateien (*)'))
        if not path: return
        if self.native.initialize(path):
            try:
                from LETZ_BEDJ.mpv_native import ROOT
                (ROOT/'libmpv_path.txt').write_text(str(Path(path).resolve()),encoding='utf-8')
            except OSError:
                self.notice.setText(tr('libmpv geladen; Bibliothekspfad konnte nicht gespeichert werden.')); self.notice.show()

    def _dialog(self, kind, disconnected):
        if self._closed or not self._dialog_guard.acquire(blocking=False):
            raise RuntimeError(tr('Ein Auswahldialog ist bereits geöffnet oder das Tool wurde geschlossen.'))
        try:
            future = Future()
            self.dialog_requested.emit(kind, future)
            return future.result()
        finally:
            self._dialog_guard.release()

    @Slot(str, object)
    def _select(self, kind, future):
        try:
            if self._closed or not self.isVisible():
                future.set_result([] if kind == 'files' else '')
            elif kind == 'files':
                paths, _ = QFileDialog.getOpenFileNames(self, tr('MP3 / MP4 auswählen'), '', tr('Medien (*.mp3 *.mp4)'))
                future.set_result(paths)
            elif kind in ('folder', 'ffmpeg'):
                future.set_result(QFileDialog.getExistingDirectory(self, 'FFmpeg-bin-Ordner' if kind == 'ffmpeg' else tr('Medienordner auswählen')))
            else:
                raise ValueError(tr('Unbekannter Auswahldialog.'))
        except Exception as exc:
            future.set_exception(exc)

    def showEvent(self,event):
        super().showEvent(event)
        if self.view is not None and not self._closed:
            self.view.page().runJavaScript("if (typeof scheduleNativeGeometry==='function') {nativeGeometryLast='';scheduleNativeGeometry();}")

    def can_close(self):
        return not self._dialog_guard.locked() and not self._drop_busy

    def shutdown(self):
        self._closed = True
        from shiboken6 import delete
        if self.native is not None:
            self.native.close(); self.native=None
        if self.view is not None:
            view, self.view = self.view, None
            view.stop(); delete(view)
        if self.profile is not None:
            delete(self.profile); self.profile = self.interceptor = None
        if self.session is not None:
            session, self.session = self.session, None
            session.close()
