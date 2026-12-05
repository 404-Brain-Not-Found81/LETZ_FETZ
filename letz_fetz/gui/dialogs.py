"""Dialoge im Metall-Design: Ordner-/Bildauswahl, LETZ_FETZ_DONE, Meldungen, Auflösung."""
from __future__ import annotations
from .language import tr

import os

from PySide6.QtCore import QDir, QRectF, QStandardPaths, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFont, QPainter
from PySide6.QtWidgets import (QAbstractItemView, QButtonGroup, QFileSystemModel, QGridLayout, QHBoxLayout, QHeaderView,
                               QLabel, QLineEdit, QPlainTextEdit, QSplitter, QTreeView, QVBoxLayout, QWidget)

from .. import config as C
from .. import display
from ..progress import format_bytes, format_duration
from .frameless import MetalDialog
from .theme import Col, font, paint_engraved_text
from .widgets import MetalButton, Plate, SectionLabel


def _label(text: str, px: int = 13, color: QColor = Col.TEXT, bold: bool = False) -> QLabel:
    lab = QLabel(text)
    lab.setFont(font(px, QFont.Weight.Bold if bold else QFont.Weight.Medium, 0.5))
    lab.setStyleSheet(f"color: {color.name()}; background: transparent;")
    return lab


class FolderPicker(MetalDialog):
    """Zum Ordner navigieren, dann einzelne Bilder ODER den ganzen Ordner übernehmen."""

    def __init__(self, parent: QWidget, mode: str, start_dir: str):
        super().__init__(parent, tr('ORDNER / BILDER WÄHLEN'))
        self.resize(1080, 680)
        self.setMinimumSize(760, 480)
        self.result_folder: str | None = None
        self.result_files: list[str] | None = None
        self._exts = C.supported_extensions(mode)

        lay = QVBoxLayout(self.body)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        nav = QHBoxLayout()
        nav.setSpacing(6)
        self.btn_up = MetalButton(tr('HOCH'), "up", height=36, font_px=12)
        self.btn_home = MetalButton(tr('START'), "home", height=36, font_px=12)
        self.btn_pics = MetalButton(tr('BILDER'), "images", height=36, font_px=12)
        self.btn_desk = MetalButton("DESKTOP", "desktop", height=36, font_px=12)
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText(tr('Pfad eingeben und Enter drücken'))
        self.path_edit.setFixedHeight(36)
        for b in (self.btn_up, self.btn_home, self.btn_pics, self.btn_desk):
            nav.addWidget(b)
        nav.addWidget(self.path_edit, 1)
        lay.addLayout(nav)

        self.dir_model = QFileSystemModel(self)
        self.dir_model.setFilter(QDir.Filter.AllDirs | QDir.Filter.NoDotAndDotDot | QDir.Filter.Drives)
        self.dir_model.setRootPath("")
        self.tree = QTreeView()
        self.tree.setModel(self.dir_model)
        for col in (1, 2, 3):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)
        self.tree.setAnimated(True)

        self.file_model = QFileSystemModel(self)
        self.file_model.setFilter(QDir.Filter.Files | QDir.Filter.NoDotAndDotDot)
        self.file_model.setNameFilters([f"*{e}" for e in self._exts])
        self.file_model.setNameFilterDisables(False)
        self.files = QTreeView()
        self.files.setModel(self.file_model)
        self.files.setRootIsDecorated(False)
        self.files.setAlternatingRowColors(True)
        self.files.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.files.setSortingEnabled(True)
        self.files.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.files.hideColumn(2)
        self.files.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.addWidget(SectionLabel(tr('ORDNER')))
        lv.addWidget(self.tree)
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.addWidget(SectionLabel(tr('BILDER IM ORDNER  ·  STRG/UMSCHALT FÜR MEHRFACHAUSWAHL')))
        rv.addWidget(self.files)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(left)
        split.addWidget(right)
        split.setSizes([340, 700])
        split.setHandleWidth(4)
        lay.addWidget(split, 1)

        bottom = QHBoxLayout()
        self.info = _label("", 13, Col.TEXT_DIM)
        bottom.addWidget(self.info, 1)
        self.btn_cancel = MetalButton(tr('ABBRECHEN'), "cancel", height=42)
        self.btn_files = MetalButton(tr('AUSWAHL ÜBERNEHMEN'), "images", height=42, min_width=230)
        self.btn_folder = MetalButton(tr('GANZEN ORDNER ÜBERNEHMEN'), "folder_ok", variant="primary", height=42)
        for b in (self.btn_cancel, self.btn_files, self.btn_folder):
            bottom.addWidget(b)
        lay.addLayout(bottom)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_files.clicked.connect(self._take_files)
        self.btn_folder.clicked.connect(self._take_folder)
        self.btn_up.clicked.connect(lambda: self.navigate(os.path.dirname(self.current.rstrip("/\\")) or self.current))
        self.btn_home.clicked.connect(lambda: self.navigate(QDir.homePath()))
        self.btn_pics.clicked.connect(lambda: self.navigate(_std(QStandardPaths.StandardLocation.PicturesLocation)))
        self.btn_desk.clicked.connect(lambda: self.navigate(_std(QStandardPaths.StandardLocation.DesktopLocation)))
        self.path_edit.returnPressed.connect(lambda: self.navigate(self.path_edit.text().strip()))
        self.tree.clicked.connect(lambda idx: self.navigate(self.dir_model.filePath(idx)))
        self.files.doubleClicked.connect(lambda _idx: self._take_files())
        self.files.selectionModel().selectionChanged.connect(lambda *_: self._update_info())
        self.file_model.directoryLoaded.connect(lambda _p: self._update_info())

        self.current = ""
        self.navigate(start_dir if start_dir and os.path.isdir(start_dir) else QDir.homePath())

    def navigate(self, path: str) -> None:
        if not path or not os.path.isdir(path):
            self.path_edit.setStyleSheet("border: 1px solid #ff4f38;")
            return
        self.path_edit.setStyleSheet("")
        self.current = os.path.abspath(path)
        self.path_edit.setText(QDir.toNativeSeparators(self.current))
        idx = self.dir_model.index(self.current)
        self.tree.setCurrentIndex(idx)
        self.tree.expand(idx)
        self.tree.scrollTo(idx)
        self.files.setRootIndex(self.file_model.setRootPath(self.current))
        self.files.clearSelection()
        self._update_info()

    def _selected_files(self) -> list[str]:
        rows = self.files.selectionModel().selectedRows(0)
        return [self.file_model.filePath(i) for i in rows if not self.file_model.isDir(i)]

    def _update_info(self) -> None:
        n = self.file_model.rowCount(self.files.rootIndex())
        sel = len(self._selected_files())
        self.info.setText((f'{n}' + tr(' Bild(er) im Ordner  ·  ') + f'{sel}' + tr(' markiert')))
        self.btn_files.setEnabled(sel > 0)
        self.btn_files.setText((tr('AUSWAHL ÜBERNEHMEN (') + f'{sel}' + ')') if sel else tr('AUSWAHL ÜBERNEHMEN'))

    def _take_files(self) -> None:
        sel = self._selected_files()
        if sel:
            self.result_folder = self.current
            self.result_files = sel
            self.accept()

    def _take_folder(self) -> None:
        self.result_folder = self.current
        self.result_files = None
        self.accept()


def _std(loc) -> str:
    path = QStandardPaths.writableLocation(loc)
    return path if path and os.path.isdir(path) else QDir.homePath()


class _Headline(QWidget):
    def __init__(self, text: str, px: int = 40, parent: QWidget | None = None):
        super().__init__(parent)
        self._text = text
        self._px = px
        self.setFixedHeight(px + 30)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint_engraved_text(p, QRectF(self.rect()), self._text, font(self._px, QFont.Weight.Black, 4.0),
                            Col.ORANGE, glow=Col.ORANGE)
        p.end()


class DoneDialog(MetalDialog):
    """Abschlussmeldung LETZ_FETZ_DONE mit Button ARCHIV."""

    def __init__(self, parent: QWidget, summary: dict, out_dir: str, seconds: float, mode: str, complete: bool):
        super().__init__(parent, "LETZ_FETZ_DONE")
        self.out_dir = out_dir
        self.resize(640, 470 if not summary["errors"] else 600)
        lay = QVBoxLayout(self.body)
        lay.setContentsMargins(18, 14, 18, 16)
        lay.setSpacing(10)

        plate = Plate()
        pv = QVBoxLayout(plate)
        pv.setContentsMargins(18, 8, 18, 12)
        pv.addWidget(_Headline("LETZ_FETZ_DONE" if complete else tr('ABGEBROCHEN'), 38))
        lay.addWidget(plate)

        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(6)
        rows = [
            (tr('BEARBEITET'), (f"{summary['done']}" + tr(' von ') + f"{summary['total']}" + tr(' Bildern'))),
            (tr('FEHLER'), str(summary["failed"])),
            (tr('GRÖSSE'), f'{format_bytes(summary["in_bytes"])}  →  {format_bytes(summary["out_bytes"])}'
                       f'   ({_pct(summary["saved_pct"])})'),
        ]
        if mode != C.MODE_CONVERT:
            rows.append((tr('ZIEL ERREICHT'), (f"{summary['reached']}" + tr(' Bild(er)  ·  Qualitätsschutz aktiv: ') + f"{summary['guard_limited']}")))
            if summary["min_ssim"] is not None:
                rows.append((tr('MIN. QUALITÄT'), f'SSIM {summary["min_ssim"]:.4f}'.replace(".", ",")
                                              + (tr('  (Schutzgrenze ') + f'{C.SSIM_GUARD:.2f}' + ')').replace(".", ",")))
        rows += [(tr('DAUER'), format_duration(seconds)), (tr('ARCHIV'), QDir.toNativeSeparators(out_dir))]
        for r, (k, v) in enumerate(rows):
            grid.addWidget(_label(k, 12, Col.TEXT_DIM, True), r, 0, Qt.AlignmentFlag.AlignTop)
            val = _label(v, 14, Col.TEXT)
            val.setWordWrap(True)
            val.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            grid.addWidget(val, r, 1)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)

        if summary["errors"]:
            lay.addWidget(SectionLabel(tr('FEHLERHAFTE DATEIEN')))
            box = QPlainTextEdit("\n".join(f"{n}: {e}" for n, e in summary["errors"]))
            box.setReadOnly(True)
            lay.addWidget(box, 1)
        else:
            lay.addStretch(1)

        btns = QHBoxLayout()
        btns.addStretch(1)
        self.btn_close2 = MetalButton(tr('SCHLIESSEN'), "close", height=46)
        self.btn_archive = MetalButton(tr('ARCHIV'), "archive", variant="primary", height=46, min_width=170,
                                       font_px=16, icon_size=20)
        btns.addWidget(self.btn_close2)
        btns.addWidget(self.btn_archive)
        lay.addLayout(btns)
        self.btn_close2.clicked.connect(self.accept)
        self.btn_archive.clicked.connect(lambda: open_folder(self.out_dir))
        self.btn_archive.setFocus()


def _pct(v: float) -> str:
    sign = "−" if v >= 0 else "+"
    return f"{sign}{abs(v):.1f} %".replace(".", ",")


def open_folder(path: str) -> None:
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))


class MessageDialog(MetalDialog):
    """Meldung/Rückfrage. buttons: Liste (Text, Symbol, primär)."""

    def __init__(self, parent: QWidget, title: str, text: str,
                 buttons: list[tuple[str, str, bool]] | None = None):
        super().__init__(parent, title)
        self.choice = -1
        self.resize(560, 260)
        lay = QVBoxLayout(self.body)
        lay.setContentsMargins(20, 18, 20, 16)
        msg = _label(text, 15, Col.TEXT)
        msg.setWordWrap(True)
        lay.addWidget(msg, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        for i, (t, ic, primary) in enumerate(buttons or [("OK", "ok", True)]):
            b = MetalButton(t, ic, variant="primary" if primary else "metal", height=42, min_width=130)
            b.clicked.connect(lambda _=False, i=i: self._pick(i))
            row.addWidget(b)
        lay.addLayout(row)

    def _pick(self, i: int) -> None:
        self.choice = i
        self.accept()


class ResolutionDialog(MetalDialog):
    """Auswahl der Auflösung der Ansicht; gilt nach dem Neustart für alle Fenster."""

    def __init__(self, parent: QWidget, current: tuple[int, int] | None):
        super().__init__(parent, tr('AUFLÖSUNG'))
        self.selected = current
        self.resize(640, 470)
        lay = QVBoxLayout(self.body)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(12)
        lay.addWidget(SectionLabel(tr('AUFLÖSUNG DER ANSICHT')))
        info = _label(tr('Fenster, Schrift, Buttons und alle Dialoge werden im gleichen Verhältnis skaliert. Die Auswahl wird gespeichert und beim nächsten Start wieder verwendet.'),
                      13, Col.TEXT_DIM)
        info.setWordWrap(True)
        lay.addWidget(info)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        self.group = QButtonGroup(self)
        self._options: list[tuple[int, int] | None] = [None, *display.RESOLUTIONS]
        for index, option in enumerate(self._options):
            button = MetalButton(display.label(option), "resolution", height=38, checkable=True,
                                 min_width=180, font_px=12)
            self.group.addButton(button, index)
            grid.addWidget(button, index // 3, index % 3)
            if option == current:
                button.setChecked(True)
        lay.addLayout(grid)
        self.current_label = _label((tr('AKTUELL: ') + f'{display.label(current)}'), 12, Col.ORANGE, True)
        lay.addWidget(self.current_label)
        lay.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        self.btn_apply = MetalButton(tr('ÜBERNEHMEN'), "ok", variant="primary", height=42, min_width=150)
        cancel = MetalButton(tr('ABBRECHEN'), "back", height=42, min_width=150)
        row.addWidget(self.btn_apply)
        row.addWidget(cancel)
        lay.addLayout(row)
        self.btn_apply.clicked.connect(self._apply)
        cancel.clicked.connect(self.reject)

    def _apply(self) -> None:
        index = self.group.checkedId()
        self.selected = self._options[index] if index >= 0 else self.selected
        self.accept()
