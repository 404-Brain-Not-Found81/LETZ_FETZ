"""Embedded audio converter with native Qt file selection and LETZ_FETZ navigation."""
from __future__ import annotations
from .language import tr

from concurrent.futures import Future
from threading import Lock

from PySide6.QtCore import QUrl, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .theme import Col, font
from .widgets import MetalButton, Plate


class MP4Page(QWidget):
    back = Signal()
    dialog_requested = Signal(str, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = self.view = self.profile = self.interceptor = None
        self._dialog_guard = Lock()
        self._closed = False
        self.dialog_requested.connect(self._select)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        top = Plate()
        top.setFixedHeight(66)
        bar = QHBoxLayout(top)
        bar.setContentsMargins(18, 12, 18, 14)
        menu = MetalButton(tr('MENÜ'), 'back', height=38)
        menu.clicked.connect(self.back.emit)
        bar.addWidget(menu)
        title = QLabel('MP4 CONVERTER/MP3 TRIMMER')
        title.setFont(font(22))
        title.setStyleSheet(f'color: {Col.ORANGE.name()}; background: transparent;')
        bar.addWidget(title, 1)
        layout.addWidget(top)
        self.notice = QLabel()
        self.notice.setWordWrap(True)
        self.notice.hide()
        layout.addWidget(self.notice)
        try:
            self._initialize(layout)
        except (ImportError, OSError, RuntimeError) as exc:
            self.shutdown()
            self.notice.setText(f'LETZ MP4 CONVERTER konnte nicht gestartet werden.\n{exc}\n'
                                'PySide6 mit Qt WebEngine und Mutagen gemäß requirements.txt installieren.')
            self.notice.show()

    def _initialize(self, layout):
        from PySide6.QtWebEngineCore import (QWebEnginePage, QWebEngineProfile,
                                            QWebEngineSettings, QWebEngineUrlRequestInterceptor)
        from PySide6.QtWebEngineWidgets import QWebEngineView
        from LETZ_MP4_CONVERTER.session import ConverterSession
        import mutagen  # dependency check before starting a local server

        self.session = ConverterSession(self._dialog)
        origin = QUrl(self.session.url)

        def allowed(url):
            return (url.scheme() == 'http' and url.host() == origin.host()
                    and url.port() == origin.port())

        class LocalOnly(QWebEngineUrlRequestInterceptor):
            def interceptRequest(self, info):
                url = info.requestUrl()
                if not allowed(url) and url.scheme() not in ('blob', 'data', 'about'):
                    info.block(True)

        class LocalPage(QWebEnginePage):
            def acceptNavigationRequest(self, url, kind, is_main_frame):
                return allowed(url) or url.toString() == 'about:blank'

            def createWindow(self, kind):
                return None

        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.interceptor = LocalOnly(self.profile)
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.profile.downloadRequested.connect(lambda request: request.cancel())
        self.view = QWebEngineView(self)
        page = LocalPage(self.profile, self.view)
        page.setBackgroundColor(Col.BG0)
        settings = page.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, False)
        self.view.setPage(page)
        from .web_locale import configure_web_locale
        configure_web_locale(page, self.session.server)
        from .file_drop import FileDrop
        self._file_drop = FileDrop(self.view, (".mp4", ".mp3"), self._drop_media, lambda: not self._closed and self.can_close())
        self.view.loadFinished.connect(self._loaded)
        layout.addWidget(self.view, 1)
        self.view.load(QUrl(self.session.url + '?embedded=1'))

    def _drop_media(self, paths, _point):
        def selected(is_trimmer):
            if self._closed or self.session is None or is_trimmer is None:
                return
            from pathlib import Path
            selected = [p for p in paths if Path(p).suffix.lower() == (".mp3" if is_trimmer else ".mp4")]
            try:
                if not selected:
                    raise RuntimeError(tr('Bitte passende MP3- bzw. MP4-Dateien auswählen.'))
                if is_trimmer:
                    self.session.controller.trimmer.select(selected[0])
                else:
                    self.session.controller.add(selected)
                self.notice.hide()
                self.view.page().runJavaScript("refresh().catch(()=>{});")
            except (OSError, RuntimeError, ValueError) as exc:
                self.notice.setText(str(exc)); self.notice.show()
        self.view.page().runJavaScript("!document.getElementById('trimmer-view').hidden", 0, selected)

    @Slot(bool)
    def _loaded(self, ok):
        if self._closed:
            return
        if not ok:
            self.notice.setText(tr('Audio-Oberfläche konnte nicht geladen werden. LETZ_FETZ neu starten.'))
            self.notice.show()
        else:
            self.notice.hide()
            self._visibility(self.isVisible())

    def _dialog(self, kind):
        # Called on HTTP worker, never create a QWidget outside the Qt GUI thread.
        if self._closed or not self._dialog_guard.acquire(blocking=False):
            raise RuntimeError(tr('Ein Auswahlfenster ist bereits geöffnet oder das Tool wurde geschlossen.'))
        try:
            result = Future()
            self.dialog_requested.emit(kind, result)
            return result.result()
        finally:
            self._dialog_guard.release()

    @Slot(str, object)
    def _select(self, kind, result):
        try:
            if self._closed or not self.isVisible():
                result.set_result([])
                return
            if kind in ('folder', 'tools'):
                value = QFileDialog.getExistingDirectory(self, tr('FFmpeg-bin-Ordner auswählen') if kind == 'tools'
                                                         else tr('MP4-Ordner auswählen (inkl. Unterordner)'))
                paths = [value] if value else []
            elif kind == 'multiple':
                paths, _ = QFileDialog.getOpenFileNames(self, tr('MP4-Dateien auswählen'), '', tr('MP4-Videos (*.mp4)'))
            else:
                mp3 = kind == 'mp3'
                value, _ = QFileDialog.getOpenFileName(self, tr('MP3-Datei zum Trimmen auswählen') if mp3 else tr('MP4-Datei auswählen'),
                                                       '', tr('MP3-Audio (*.mp3)') if mp3 else tr('MP4-Videos (*.mp4)'))
                paths = [value] if value else []
            result.set_result(paths)
        except Exception as exc:
            result.set_exception(exc)

    def _visibility(self, visible):
        if self.view is not None:
            self.view.page().runJavaScript(f'window.letzSetEmbeddedVisible?.({str(visible).lower()})')

    def showEvent(self, event):
        super().showEvent(event)
        self._visibility(True)

    def hideEvent(self, event):
        self._visibility(False)
        super().hideEvent(event)

    def can_close(self):
        return not self._dialog_guard.locked() and (self.session is None or not self.session.busy())

    def shutdown(self):
        self._closed = True
        if self.view is not None:
            from shiboken6 import delete
            view, self.view = self.view, None
            view.stop()
            delete(view)
        if self.profile is not None:
            from shiboken6 import delete
            delete(self.profile)
            self.profile = self.interceptor = None
        if self.session is not None:
            session, self.session = self.session, None
            session.close()
