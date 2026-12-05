"""LETZ_BOOKMARK in the existing LETZ_FETZ window and navigation."""
from __future__ import annotations
from .language import tr

from pathlib import Path

from PySide6.QtCore import QUrl, Signal
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from LETZ_BOOKMARK.backend.session import BookmarkSession
from .widgets import MetalButton, Plate
from .theme import Col, font


class BookmarkPage(QWidget):
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = None
        self.view = None
        self.profile = None
        self.interceptor = None
        self.load_notice = None
        self.initial_load_finished = False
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
        title = QLabel('BOOKMARK_MANAGER')
        title.setFont(font(22))
        title.setStyleSheet(f'color: {Col.ORANGE.name()}; background: transparent;')
        bar.addWidget(title, 1)
        layout.addWidget(top)
        try:
            self._initialize(layout)
        except (ImportError, OSError, RuntimeError) as exc:
            self.shutdown()
            notice = QLabel(f'LETZ_BOOKMARK konnte nicht gestartet werden.\n{exc}\n'
                            'PySide6 einschließlich Qt WebEngine prüfen und LETZ_FETZ neu starten.')
            notice.setWordWrap(True)
            layout.addWidget(notice, 1)

    def _initialize(self, layout):
        from PySide6.QtWebEngineCore import (QWebEnginePage, QWebEngineProfile,
                                            QWebEngineSettings, QWebEngineUrlRequestInterceptor)
        from PySide6.QtWebEngineWidgets import QWebEngineView

        self.session = BookmarkSession()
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
                return (allowed(url) or url.toString() == 'about:blank'
                        or url.toString().startswith('blob:' + origin.toString()))

            def createWindow(self, kind):
                return None

        # Off-the-record profile; neither persistent storage nor HTTP cache.
        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
        self.interceptor = LocalOnly(self.profile)
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.view = QWebEngineView(self)
        page = LocalPage(self.profile, self.view)
        page.setBackgroundColor(Col.BG0)
        settings = page.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, False)
        self.view.setPage(page)
        from .web_locale import configure_web_locale
        configure_web_locale(page, self.session.server)
        self.profile.downloadRequested.connect(self._download)
        self.view.loadFinished.connect(self._loaded)
        self.load_notice = QLabel('LETZ_BOOKMARK konnte nicht geladen werden. Bitte LETZ_FETZ neu starten.')
        self.load_notice.setWordWrap(True)
        self.load_notice.hide()
        layout.addWidget(self.load_notice, 1)
        layout.addWidget(self.view, 1)
        self.view.load(QUrl(self.session.url + '?embedded=1'))

    def _loaded(self, ok):
        if self.initial_load_finished:
            return
        self.initial_load_finished = True
        if not ok and self.session is not None:
            self.view.hide()
            self.load_notice.show()

    def _download(self, request):
        # Only the locally generated HTML export is allowed.
        if (request.suggestedFileName() != 'LETZ_Bookmarks.html'
                or self.session is None
                or not request.url().toString().startswith('blob:' + self.session.url)):
            request.cancel()
            self._export_status(tr('Unzulässiger Download abgebrochen.'), True)
            return
        path, _ = QFileDialog.getSaveFileName(self, tr('BOOKMARKS EXPORTIEREN'),
                                              str(Path.home() / 'LETZ_Bookmarks.html'),
                                              'Bookmark-HTML (*.html *.htm)')
        if not path:
            request.cancel()
            self._export_status(tr('Export abgebrochen.'))
            return
        target = Path(path)
        if target.suffix.lower() not in ('.html', '.htm'):
            target = Path(str(target) + '.html')
            if target.exists():
                # Ask again with the actual filename so the dialog confirms overwrite.
                path, _ = QFileDialog.getSaveFileName(self, tr('BOOKMARKS EXPORTIEREN'), str(target),
                                                     'Bookmark-HTML (*.html *.htm)')
                if not path or Path(path).suffix.lower() not in ('.html', '.htm'):
                    request.cancel()
                    self._export_status(tr('Export abgebrochen.'))
                    return
                target = Path(path)
        request.setDownloadDirectory(str(target.parent))
        request.setDownloadFileName(target.name)
        request.stateChanged.connect(lambda state: self._download_state(state))
        request.accept()

    def _download_state(self, state):
        from PySide6.QtWebEngineCore import QWebEngineDownloadRequest
        states = QWebEngineDownloadRequest.DownloadState
        if state == states.DownloadCompleted:
            self._export_status(tr('Bookmark-HTML gespeichert.'))
        elif state == states.DownloadInterrupted:
            self._export_status(tr('Export fehlgeschlagen.'), True)
        elif state == states.DownloadCancelled:
            self._export_status(tr('Export abgebrochen.'))

    def _export_status(self, message, error=False):
        import json
        if self.view is not None:
            self.view.page().runJavaScript(f'window.letzExportStatus?.({json.dumps(message)}, {str(error).lower()})')

    def shutdown(self):
        from shiboken6 import delete
        session, self.session = self.session, None
        if self.view is not None:
            view, self.view = self.view, None
            view.stop()
            delete(view)  # destroy the page before its non-default profile
        if self.profile is not None:
            delete(self.profile)
            self.profile = self.interceptor = None
        if session is not None:
            session.close()
