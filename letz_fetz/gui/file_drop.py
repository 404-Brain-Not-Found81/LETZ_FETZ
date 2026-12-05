"""Local file drops on Qt widgets and embedded browser surfaces."""
from pathlib import Path
from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtWidgets import QApplication, QWidget


def local_files(event, extensions, verify=False):
    return [url.toLocalFile() for url in event.mimeData().urls()
            if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in extensions
            and (not verify or Path(url.toLocalFile()).is_file())]


class FileDrop(QObject):
    def __init__(self, scope, extensions, callback, enabled=lambda: True):
        super().__init__(scope)
        self.scope, self.extensions, self.callback, self.enabled = scope, extensions, callback, enabled
        scope.setAcceptDrops(True)
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind not in (QEvent.Type.DragEnter, QEvent.Type.DragMove, QEvent.Type.Drop):
            return False
        if not isinstance(obj, QWidget) or not (obj is self.scope or self.scope.isAncestorOf(obj)):
            return False
        if not event.mimeData().hasUrls() or not any(u.isLocalFile() for u in event.mimeData().urls()):
            return False
        paths = local_files(event, self.extensions, kind == QEvent.Type.Drop)
        if not paths or not self.enabled():
            event.ignore()
            return True
        event.setDropAction(Qt.DropAction.CopyAction)
        event.accept()
        if kind == QEvent.Type.Drop:
            point = self.scope.mapFromGlobal(obj.mapToGlobal(event.position().toPoint()))
            self.callback(paths, point)
        return True
