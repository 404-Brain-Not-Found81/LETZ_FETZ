"""Start der Qt-Anwendung."""
from __future__ import annotations

import sys

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication

from .. import config as C
from .. import display
from . import icons
from .main_window import MainWindow
from .theme import init_theme
from .language import language


def run() -> int:
    if sys.platform == "win32":                 # eigenes Taskleisten-Symbol statt Python-Logo
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("letzfetz.bildwerkstatt")
        except (AttributeError, OSError):
            pass
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    display.apply_environment(display.load_resolution())   # muss vor der QApplication stehen
    # Qt WebEngine can then be loaded lazily when BOOKMARK is first opened.
    QGuiApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(C.APP_NAME)
    app.setApplicationVersion(C.VERSION)
    app.setWindowIcon(icons.app_icon())
    init_theme(app)
    tr = QTranslator(app)                       # deutsche Qt-Standardtexte (Spaltenköpfe, Kontextmenüs)
    QLocale.setDefault(QLocale("de_DE" if language() == "de" else "en_GB"))
    if language() == "de" and tr.load(QLocale(QLocale.Language.German), "qtbase", "_",
               QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(tr)
    win = MainWindow()
    win.show()
    return app.exec()
