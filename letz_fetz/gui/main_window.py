"""Hauptfenster: Startkacheln und Werkstatt (Auswahl, Vorschau, LETZ_FETZ, Fortschritt)."""
from __future__ import annotations

import os
import sys

from PySide6.QtCore import QPoint, QProcess, QProcessEnvironment, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPixmap
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QListView, QListWidget, QListWidgetItem,
                               QScrollArea, QStackedWidget, QVBoxLayout, QWidget)

from .. import config as C
from .. import display
from ..files import filter_supported, list_images, output_dir
from ..progress import EtaEstimator, format_bytes, format_duration
from . import icons
from .file_drop import FileDrop
from .language import tr, language, save_language
from .dialogs import DoneDialog, FolderPicker, MessageDialog, ResolutionDialog, open_folder
from .frameless import MetalWindow
from .theme import Col, alpha, font, paint_engraved_text
from .widgets import (ROLE_INFO, ROLE_ON, ROLE_PATH, ROLE_PIXMAP, ROLE_STATE, ElidedLabel, MenuTile,
                      MetalButton, MetalProgressBar, Plate, SectionLabel, ThumbDelegate)

MODE_TITLES = {
    C.MODE_COMPRESS: tr('BILDKOMPRIMIERUNG'),
    C.MODE_CONVERT: tr('BILDKONVERTER'),
    C.MODE_BOTH: tr('KOMPRIMIERUNG & KONVERTER'),
}


def _label(text: str = "", px: int = 13, color: QColor = Col.TEXT_DIM, bold: bool = False) -> QLabel:
    lab = QLabel(text)
    lab.setFont(font(px, QFont.Weight.Bold if bold else QFont.Weight.Medium, 0.6))
    lab.setStyleSheet(f"color: {color.name()}; background: transparent;")
    return lab


# --- Startseite ----------------------------------------------------------------------

class HeroTitle(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(170)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        paint_engraved_text(p, QRectF(0, 6, w, 96), "LETZ_FETZ", font(78, QFont.Weight.Black, 8.0),
                            Col.ORANGE, glow=Col.ORANGE)
        y = 118
        subtitle = tr('BILDWERKSTATT  ·  TERMINE  ·  CALCULATOR  ·  TABLEVIEWER  ·  SHORTPROMPTS  ·  BOOKMARK  ·  MP4  ·  BEDJ BETA_V0.7.1')
        sub_font = font(15, QFont.Weight.Bold, 2.0)
        while QFontMetricsF(sub_font).horizontalAdvance(subtitle) > w - 80 and sub_font.pixelSize() > 10:
            sub_font.setPixelSize(sub_font.pixelSize() - 1)
        gap = QFontMetricsF(sub_font).horizontalAdvance(subtitle) / 2 + 18   # Linien neben dem Text
        line = max(0, min(150, w / 2 - gap - 12))
        p.fillRect(QRectF(w / 2 - gap - line, y, line, 2), alpha(Col.ORANGE, 200))
        p.fillRect(QRectF(w / 2 + gap, y, line, 2), alpha(Col.ORANGE, 200))
        paint_engraved_text(p, QRectF(0, y - 14, w, 30), subtitle, sub_font, Col.STEEL)
        paint_engraved_text(p, QRectF(0, 136, w, 26), tr('BILDER  ·  TERMINPLANER  ·  RECHNER  ·  TABELLEN  ·  KURZPROMPTS  ·  LESEZEICHEN  ·  AUDIO  ·  DJ'),
                            font(11, QFont.Weight.DemiBold, 1.8), Col.TEXT_DIM)
        p.end()


class StartPage(QWidget):
    chosen = Signal(str)

    def __init__(self, threads: int, workers: int, parent=None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        scroll.setWidget(content)
        outer.addWidget(scroll)
        lay = QVBoxLayout(content)
        lay.setContentsMargins(30, 8, 30, 8)
        lay.setSpacing(0)
        lay.addStretch(1)
        lay.addWidget(HeroTitle())
        lay.addSpacing(8)
        tiles = [
            (C.MODE_COMPRESS, tr('BILDKOMPRIMIERUNG'), "compress", tr('Bilder um 20 %, 50 % oder 80 % verkleinern')),
            (C.MODE_CONVERT, tr('BILDKONVERTER'), "convert", tr('Bilder nach PNG, WEBP, JPEG, JPG oder ICO umwandeln')),
            (C.MODE_BOTH, tr('KOMPRIMIERUNG & KONVERTER'), "both", tr('Umwandeln und komprimieren in einem Durchgang')),
            (C.MODE_TERMIN, tr('TERMIN-TOOL'), "calendar", tr('Termine anlegen, bearbeiten, löschen und speichern')),
            (C.MODE_MASSEFFECT_CALC, "CALCULATOR", "calculator", tr('Ganzzahlrechnung mit beliebig langen Zahlen und Schritten')),
            (C.MODE_MASSEFFECT_TABLE, "TABLEVIEWER", "table", tr('CSV-/TXT-Tabellen anzeigen, durchsuchen und navigieren')),
            (C.MODE_SHORTPROMPTS, "SHORTPROMPTS", "shortprompts", tr('Kurzprompts suchen, verwalten, kopieren und kombinieren')),
            (C.MODE_BOOKMARK, "BOOKMARK_MANAGER", "bookmark", tr('Browser-Lesezeichen importieren, organisieren und exportieren')),
            (C.MODE_MP4, "MP4 CONVERTER/MP3 TRIMMER", "mp4", tr('MP4 nach MP3 konvertieren und MP3 exakt schneiden')),
            (C.MODE_BEDJ, "LETZ_BEDJ", "bedj", tr('Zwei Decks, Playlist, Crossfade und Video · ') + C.BEDJ_BADGE),
        ]
        tiles.sort(key=lambda tile: tr(tile[1]).casefold())
        self.tiles = []
        for row_number, group in enumerate((tiles[:4], tiles[4:7], tiles[7:])):
            row = QHBoxLayout()
            row.setSpacing(16)
            row.addStretch(1)
            for mode, caption, icon, hint in group:
                tile = MenuTile(tr(caption), icon, tr(hint), badge=C.BEDJ_BADGE if mode == C.MODE_BEDJ else "", new=mode in C.NEW_MODES)
                tile.clicked.connect(lambda _=False, m=mode: self.chosen.emit(m))
                row.addWidget(tile)
                self.tiles.append(tile)
            row.addStretch(1)
            lay.addLayout(row)
            if row_number < 2:
                lay.addSpacing(6)
        lay.addSpacing(5)
        hint = _label(tr('MENÜPUNKT WÄHLEN'), 12, Col.TEXT_DIM, True)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(hint)
        lay.addStretch(3)
        foot = _label((f'{threads}' + tr(' THREADS ERKANNT  ·  ') + f'{workers}' + ' WORKER-BUDGET  ·  V' + f'{C.VERSION}'), 11, Col.TEXT_DIM, True)
        foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(foot)


# --- Vorschau-Raster -------------------------------------------------------------------

class ThumbGrid(QListWidget):
    toggled = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setMovement(QListView.Movement.Static)
        self.setUniformItemSizes(True)
        self.setLayoutMode(QListView.LayoutMode.Batched)
        self.setBatchSize(200)
        self.setSpacing(2)
        self.setGridSize(ThumbDelegate.TILE + QSize(4, 4))
        self.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.setMouseTracking(True)
        self.setItemDelegate(ThumbDelegate(self))
        self.setVerticalScrollMode(QListView.ScrollMode.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(24)
        self.setStyleSheet("QListWidget { background: #0a0a0b; border: 1px solid #2a2a2f; }")
        self.locked = False
        self.itemClicked.connect(self._toggle)

    def _toggle(self, item: QListWidgetItem) -> None:
        if self.locked or item.data(ROLE_STATE) != "ok":
            return
        item.setData(ROLE_ON, not bool(item.data(ROLE_ON)))
        self.toggled.emit()

    def paintEvent(self, e):
        super().paintEvent(e)
        if self.count() == 0:
            p = QPainter(self.viewport())
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            r = QRectF(self.viewport().rect())
            icons.paint_icon(p, "images", QRectF(r.center().x() - 34, r.center().y() - 70, 68, 68),
                             alpha(Col.STEEL, 90))
            paint_engraved_text(p, r.adjusted(0, 40, 0, 0), tr('NOCH KEINE BILDER GELADEN'),
                                font(18, QFont.Weight.Bold, 4.0), alpha(Col.TEXT, 150))
            paint_engraved_text(p, r.adjusted(0, 92, 0, 0), tr('»ORDNER / BILDER WÄHLEN« ANKLICKEN'),
                                font(12, QFont.Weight.DemiBold, 2.5), Col.TEXT_DIM)
            p.end()


# --- Werkstatt --------------------------------------------------------------------------

class WorkPage(QWidget):
    back = Signal()

    def __init__(self, main: "MainWindow", threads: int, workers: int):
        super().__init__(main)
        self.main = main
        self.threads, self.workers = threads, workers
        self.mode = C.MODE_COMPRESS
        self.folder: str | None = None
        self.paths: list[str] = []
        self.generation = 0
        self.loader: ThumbLoader | None = None
        self.runner: BatchRunner | None = None
        self.loading = False
        self.last_dir = ""
        self._results: list[dict] = []
        self._weights: dict[str, int] = {}
        self._eta: EtaEstimator | None = None
        self._out_dir = ""
        self._last_name = ""
        self._locked = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)

        # Kopfzeile
        top = Plate()
        top.setFixedHeight(66)
        tl = QHBoxLayout(top)
        tl.setContentsMargins(18, 12, 18, 14)
        self.btn_back = MetalButton(tr('MENÜ'), "back", height=38)
        self.title = _label("", 22, Col.ORANGE, True)
        self.btn_pick = MetalButton(tr('ORDNER / BILDER WÄHLEN'), "folder", height=38, min_width=250)
        tl.addWidget(self.btn_back)
        tl.addSpacing(14)
        tl.addWidget(self.title, 1)
        tl.addWidget(self.btn_pick)
        lay.addWidget(top)

        # Einstellungen
        opts = Plate(rivets=False, accent=False)
        ol = QVBoxLayout(opts)
        ol.setContentsMargins(16, 10, 16, 10)
        ol.setSpacing(8)
        self.level_box = QWidget()
        lb = QHBoxLayout(self.level_box)
        lb.setContentsMargins(0, 0, 0, 0)
        lb.setSpacing(6)
        lb.addWidget(SectionLabel(tr('KOMPRESSION')))
        self.level_group = QButtonGroup(self)
        for i, (lvl, ic) in enumerate(zip(C.COMPRESSION_LEVELS, ("gauge1", "gauge2", "gauge3"))):
            b = MetalButton(f"{lvl} %", ic, height=36, checkable=True, min_width=96, font_px=13)
            b.setToolTip((tr('Ziel: Datei mindestens ') + f'{lvl}' + tr(' % kleiner – bei garantierter Bildqualität')))
            self.level_group.addButton(b, lvl)
            lb.addWidget(b)
        self.level_group.button(50).setChecked(True)
        lb.addStretch(1)
        self.format_box = QWidget()
        fb = QHBoxLayout(self.format_box)
        fb.setContentsMargins(0, 0, 0, 0)
        fb.setSpacing(6)
        fb.addWidget(SectionLabel(tr('ZIELFORMAT')))
        self.format_group = QButtonGroup(self)
        self._formats = list(C.TARGET_FORMATS)
        for i, fmt in enumerate(self._formats):
            b = MetalButton(fmt.upper(), "file", height=36, checkable=True, min_width=88, font_px=13)
            b.setToolTip(tr(C.ICO_SOURCE_HINT) if fmt == "ico" else (tr('Ausgabe als .') + f'{fmt}'))
            self.format_group.addButton(b, i)
            fb.addWidget(b)
        self.format_group.button(self._formats.index("webp")).setChecked(True)
        fb.addStretch(1)
        # Zwei getrennte Zeilen verhindern Überlauf mit fünf Zielformaten.
        ol.addWidget(self.level_box)
        ol.addWidget(self.format_box)
        self.ico_hint = _label(tr(C.ICO_SOURCE_HINT), 12, Col.TEXT)
        self.ico_hint.setWordWrap(True)
        self.ico_hint.hide()
        ol.addWidget(self.ico_hint)
        self.source_label = ElidedLabel(tr('QUELLE: –'), 12)
        ol.addWidget(self.source_label)
        lay.addWidget(opts)

        # Vorschau
        self.grid = ThumbGrid()
        lay.addWidget(self.grid, 1)
        self._file_drop = FileDrop(self.grid, C.CONVERTIBLE_EXT, self._drop_images, lambda: not self._locked and not self.loading)

        sel = QHBoxLayout()
        self.sel_label = _label("", 13, Col.TEXT, True)
        self.btn_all = MetalButton(tr('ALLE AN / AUS'), "select", height=34, font_px=12)
        sel.addWidget(self.sel_label, 1)
        sel.addWidget(self.btn_all)
        lay.addLayout(sel)

        # Fortschritt + Aktion
        bottom = Plate()
        bottom.setFixedHeight(92)
        bl = QHBoxLayout(bottom)
        bl.setContentsMargins(18, 12, 18, 14)
        bl.setSpacing(12)
        pv = QVBoxLayout()
        pv.setSpacing(6)
        self.bar = MetalProgressBar()
        self.status = ElidedLabel(tr('BEREIT'), 12, Col.TEXT_DIM)
        pv.addWidget(self.bar)
        pv.addWidget(self.status)
        bl.addLayout(pv, 1)
        self.btn_archive = MetalButton(tr('ARCHIV'), "archive", height=56, min_width=150, font_px=15, icon_size=20)
        self.btn_go = MetalButton("LETZ_FETZ", "bolt", variant="primary", height=56, min_width=230,
                                  font_px=20, icon_size=24, rivets=True)
        bl.addWidget(self.btn_archive)
        bl.addWidget(self.btn_go)
        lay.addWidget(bottom)

        foot = _label((f'{threads}' + tr(' THREADS ERKANNT  ·  ') + f'{workers}' + tr(' WORKER (THREADS − 1)  ·  OHNE CACHE · OHNE INDEX · OHNE DATENBANK')), 10, Col.TEXT_DIM, True)
        lay.addWidget(foot)

        self.btn_back.clicked.connect(self._go_back)
        self.btn_pick.clicked.connect(self.pick)
        self.btn_all.clicked.connect(self._toggle_all)
        self.btn_go.clicked.connect(self.start)
        self.btn_archive.clicked.connect(lambda: open_folder(self._archive_path()))
        self.grid.toggled.connect(self._refresh)
        self.level_group.idClicked.connect(lambda _id: self._refresh())
        self.format_group.idClicked.connect(lambda _id: self._refresh())

        self._clock = QTimer(self)
        self._clock.setInterval(500)
        self._clock.timeout.connect(self._update_status)

    # --- Modus -------------------------------------------------------------------------
    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.title.setText(MODE_TITLES[mode])
        self.level_box.setVisible(mode in (C.MODE_COMPRESS, C.MODE_BOTH))
        self.format_box.setVisible(mode in (C.MODE_CONVERT, C.MODE_BOTH))
        self._clear()

    def _clear(self) -> None:
        self._stop_loader()
        self.generation += 1
        self.grid.clear()
        self.paths = []
        self.folder = None
        self.source_label.setText(tr('QUELLE: –   ·   ZIEL: –'))
        self.bar.set_value(0, "")
        self.status.setText(tr('BEREIT – ORDNER ODER BILDER WÄHLEN'))
        self._refresh()

    def _go_back(self) -> None:
        self._clear()
        self.back.emit()

    # --- Laden ---------------------------------------------------------------------------
    def _drop_images(self, files, _point):
        paths, skipped = filter_supported(files, self.mode)
        if not paths:
            MessageDialog(self.main, tr("HINWEIS"), tr("In der Auswahl wurden keine passenden Bilder gefunden.")).exec()
            return
        # Same output-folder convention as the existing picker; first source folder
        # is used for a selection spanning several directories.
        folder = os.path.dirname(paths[0])
        self.last_dir = folder
        self._load(folder, paths, skipped)

    def pick(self) -> None:
        dlg = FolderPicker(self.main, self.mode, self.last_dir or self.folder or "")
        if not dlg.exec() or not dlg.result_folder:
            return
        folder = dlg.result_folder
        self.last_dir = folder
        try:
            if dlg.result_files is None:
                paths, skipped = list_images(folder, self.mode)
            else:
                paths, skipped = filter_supported(dlg.result_files, self.mode)
        except OSError as exc:
            MessageDialog(self.main, tr('HINWEIS'), (tr('Ordner kann nicht gelesen werden:\n') + f'{exc}')).exec()
            return
        if not paths:
            extra = "\nIm Modus BILDKOMPRIMIERUNG werden PNG, JPEG/JPG und WEBP bearbeitet." \
                if self.mode == C.MODE_COMPRESS else ""
            MessageDialog(self.main, tr('HINWEIS'), tr('In der Auswahl wurden keine passenden Bilder gefunden.') + extra).exec()
            return
        self._load(folder, paths, skipped)

    def _load(self, folder: str, paths: list[str], skipped: int) -> None:
        from .workers import ThumbLoader  # Bildbibliotheken erst nach der Ordnerauswahl laden
        self._clear()
        self.folder = folder
        self.paths = paths
        skip_txt = ('   ·   ' + f'{skipped}' + tr(' Datei(en) in diesem Modus nicht unterstützt')) if skipped else ""
        self.source_label.setText((tr('QUELLE: ') + f'{os.path.normpath(folder)}' + '   ·   ' + f'{len(paths)}' + tr(' Bild(er)') + f'{skip_txt}' + tr('   ·   ZIEL: ') + f'{os.path.normpath(output_dir(folder))}'))
        self.grid.setUpdatesEnabled(False)
        for p in paths:
            it = QListWidgetItem(os.path.basename(p))
            it.setData(ROLE_PATH, p)
            it.setData(ROLE_STATE, "loading")
            it.setData(ROLE_ON, True)
            it.setToolTip(p)
            self.grid.addItem(it)
        self.grid.setUpdatesEnabled(True)
        self.loading = True
        self.loader = ThumbLoader(self.generation, paths, self.workers, self)
        self.loader.loaded.connect(self._thumb_loaded)
        self.loader.failed.connect(self._thumb_failed)
        self.loader.progress.connect(self._thumb_progress)
        self.loader.start()
        self._refresh()

    def _stop_loader(self) -> None:
        if self.loader is not None:
            self.loader.stop()
            self.loader.wait(5000)
            self.loader = None
        self.loading = False

    def _thumb_loaded(self, gen: int, i: int, img, info: dict) -> None:
        if gen != self.generation:
            return
        it = self.grid.item(i)
        it.setData(ROLE_PIXMAP, QPixmap.fromImage(img))
        it.setData(ROLE_INFO, info)
        it.setData(ROLE_STATE, "ok")

    def _thumb_failed(self, gen: int, i: int, err: str) -> None:
        if gen != self.generation:
            return
        it = self.grid.item(i)
        it.setData(ROLE_STATE, "error")
        it.setData(ROLE_ON, False)
        it.setData(ROLE_INFO, {"label": tr('nicht lesbar')})
        it.setToolTip(f"{it.data(ROLE_PATH)}\n{err}")

    def _thumb_progress(self, gen: int, done: int, total: int) -> None:
        if gen != self.generation:
            return
        self.bar.set_value(done / total, (tr('VORSCHAU ') + f'{done}' + ' / ' + f'{total}'))
        if done >= total:
            self.loading = False
            self.bar.set_value(0, "")
            self.status.setText(tr('VORSCHAU FERTIG – BILDER ANKLICKEN ZUM AB-/ANWÄHLEN, DANN LETZ_FETZ'))
            self._refresh()

    # --- Auswahl -------------------------------------------------------------------------
    def _items(self):
        return [self.grid.item(i) for i in range(self.grid.count())]

    def _selected(self) -> list[QListWidgetItem]:
        return [it for it in self._items() if it.data(ROLE_STATE) == "ok" and it.data(ROLE_ON)]

    def _toggle_all(self) -> None:
        ok = [it for it in self._items() if it.data(ROLE_STATE) == "ok"]
        new = not all(it.data(ROLE_ON) for it in ok)
        for it in ok:
            it.setData(ROLE_ON, new)
        self._refresh()

    def _refresh(self) -> None:
        ico_active = self.mode in (C.MODE_CONVERT, C.MODE_BOTH) and self._formats[self.format_group.checkedId()] == "ico"
        self.ico_hint.setText(tr(C.ICO_SOURCE_HINT) + (tr('  ·  7 feste Icon-Größen; Kompressionsziel nicht garantiert.')
                                                  if self.mode == C.MODE_BOTH else tr('  ·  7 feste Icon-Größen.')))
        self.ico_hint.setVisible(ico_active)
        sel = self._selected()
        total = self.grid.count()
        size = sum((it.data(ROLE_INFO) or {}).get("bytes", 0) for it in sel)
        self.sel_label.setText((f'{len(sel)}' + ' / ' + f'{total}' + tr(' BILDER AUSGEWÄHLT  ·  ') + f'{format_bytes(size)}') if total
                               else tr('KEINE BILDER'))
        busy = self.runner is not None or self._locked
        self.btn_go.setEnabled(bool(sel) and not self.loading and not busy)
        self.btn_all.setEnabled(total > 0 and not busy and not self.loading)
        self.btn_archive.setEnabled(bool(self.folder) and os.path.isdir(self._archive_path()) and not busy)

    def _archive_path(self) -> str:
        return output_dir(self.folder) if self.folder else ""

    # --- LETZ_FETZ ----------------------------------------------------------------------
    def start(self) -> None:
        from ..batch import build_jobs, pixel_weight  # schwere Engine erst bei Bedarf
        from .workers import BatchRunner
        sel = self._selected()
        if not sel or self.runner is not None:
            return
        paths = [it.data(ROLE_PATH) for it in sel]
        level = self.level_group.checkedId() if self.mode != C.MODE_CONVERT else None
        target = self._formats[self.format_group.checkedId()] if self.mode != C.MODE_COMPRESS else None
        try:
            self._out_dir, jobs = build_jobs(paths, self.folder, self.mode, level, target, self.workers)
        except OSError as exc:
            MessageDialog(self.main, tr('HINWEIS'), (tr('Ordner ') + f'{C.OUTPUT_DIR_NAME}' + tr(' kann nicht angelegt werden:\n') + f'{exc}')).exec()
            return
        self._weights = {}
        for it in sel:
            info = it.data(ROLE_INFO) or {}
            w = info.get("width", 0) * info.get("height", 0)
            self._weights[it.data(ROLE_PATH)] = w if w > 0 else pixel_weight(it.data(ROLE_PATH))
        self._results = []
        self._eta = EtaEstimator(sum(self._weights.values()))
        self._total = len(jobs)
        self._last_name = ""
        self._lock(True)
        self.bar.set_value(0, f"0 % · 0 / {self._total}")
        self.bar.set_running(True)
        self.runner = BatchRunner(jobs, self.workers, self)
        self.runner.result.connect(self._on_result)
        self.runner.finished_all.connect(self._on_finished)
        self.runner.start()
        self._clock.start()
        self._update_status()

    def _lock(self, on: bool) -> None:
        """Während der Bearbeitung sind alle Eingaben gesperrt (Auswahl bleibt sichtbar)."""
        self._locked = on
        for w in (self.btn_back, self.btn_pick, self.level_box, self.format_box):
            w.setEnabled(not on)
        self.grid.locked = on
        self._refresh()

    def _on_result(self, res: dict) -> None:
        self._results.append(res)
        self._eta.add(self._weights.get(res["src"], 1))
        self._last_name = os.path.basename(res["src"])
        n = len(self._results)
        self.bar.set_value(self._eta.fraction, f"{self._eta.fraction * 100:.0f} %  ·  {n} / {self._total}")
        self._update_status()

    def _update_status(self) -> None:
        if self._eta is None or self.runner is None:
            return
        rem = self._eta.remaining()
        rest = tr('WIRD BERECHNET …') if rem is None else f"≈ {format_duration(rem)}"
        last = (tr('   ·   ZULETZT: ') + f'{self._last_name}') if self._last_name else ""
        self.status.setText((tr('VERSTRICHEN ') + f'{format_duration(self._eta.elapsed())}' + tr('   ·   REST ') + f'{rest}' + '   ·   ' + f'{self.workers}' + ' WORKER' + f'{last}'))

    def _on_finished(self, complete: bool) -> None:
        self._clock.stop()
        seconds = self._eta.elapsed() if self._eta else 0.0
        if self.runner is not None:
            self.runner.wait()
        self.runner = None
        self.bar.set_running(False)
        from ..batch import summarize
        summary = summarize(self._results, self._total)
        self.bar.set_value(1.0 if complete else self._eta.fraction,
                           "LETZ_FETZ_DONE" if complete else tr('ABGEBROCHEN'))
        self.status.setText(('LETZ_FETZ_DONE  ·  ' + f"{summary['done']}" + ' / ' + f"{summary['total']}" + tr(' BILDER  ·  ') + f"{format_bytes(summary['in_bytes'])}" + ' → ' + f"{format_bytes(summary['out_bytes'])}" + tr('  ·  DAUER ') + f'{format_duration(seconds)}') if complete else tr('ABGEBROCHEN'))
        self._lock(False)
        self._eta = None
        if complete and not self.main.closing:
            DoneDialog(self.main, summary, self._out_dir, seconds, self.mode, complete).exec()

    def busy(self) -> bool:
        return self.runner is not None

    def shutdown(self) -> None:
        self._stop_loader()
        if self.runner is not None:
            self.runner.stop()
            self.runner.wait()


# --- Hauptfenster ------------------------------------------------------------------------

class MainWindow(MetalWindow):
    def __init__(self):
        super().__init__(tr(C.APP_TITLE.upper()), resolution_button=True)
        self.closing = False
        self.threads, self.workers = C.detect_threads()
        self._pages: dict[str, QWidget] = {}    # Werkzeuge erst bei erster Benutzung erstellen
        self.resize(1240, 820)
        self.setMinimumSize(980, 680)
        self.resolution = display.load_resolution()
        self._apply_resolution_size()
        self.title_bar.btn_res.clicked.connect(self.choose_resolution)
        self.title_bar.btn_en.clicked.connect(lambda: self.choose_language("en"))
        self.title_bar.btn_de.clicked.connect(lambda: self.choose_language("de"))
        lay = QVBoxLayout(self.body)
        lay.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()
        self.start_page = StartPage(self.threads, self.workers)
        self.stack.addWidget(self.start_page)
        lay.addWidget(self.stack)
        self.start_page.chosen.connect(self.open_mode)

    def _page(self, key: str, factory) -> QWidget:
        """Erstellt eine Werkzeugseite genau beim ersten Aufruf, nie beim Start."""
        page = self._pages.get(key)
        if page is None:
            page = factory()
            self._pages[key] = page
            self.stack.addWidget(page)
            page.back.connect(lambda: self._show(self.start_page, tr(C.APP_TITLE.upper())))
        return page

    @property
    def work_page(self) -> WorkPage:
        return self._page("work", lambda: WorkPage(self, self.threads, self.workers))

    @property
    def termin_page(self):
        def create():
            from .termin_page import TerminPage
            return TerminPage(self)
        return self._page("termin", create)

    @property
    def calc_page(self):
        def create():
            from .masseffect_pages import MasseffectCalcPage
            return MasseffectCalcPage(self)
        return self._page("calc", create)

    @property
    def table_page(self):
        def create():
            from .masseffect_pages import MasseffectTablePage
            return MasseffectTablePage(self)
        return self._page("table", create)

    @property
    def shortprompts_page(self):
        def create():
            from .shortprompts_page import ShortpromptsPage
            return ShortpromptsPage(self)
        return self._page("shortprompts", create)

    @property
    def bookmark_page(self):
        def create():
            from .bookmark_page import BookmarkPage
            return BookmarkPage(self)
        return self._page("bookmark", create)

    @property
    def mp4_page(self):
        def create():
            from .mp4_page import MP4Page
            return MP4Page(self)
        return self._page("mp4", create)

    @property
    def bedj_page(self):
        from .bedj_page import BedjPage
        return self._page("bedj", lambda: BedjPage(self))

    # --- Auflösung -----------------------------------------------------------------------
    def _resolution_tooltip(self) -> None:
        self.title_bar.btn_res.setToolTip((tr('Auflösung der Ansicht wählen – gespeichert: ') + f'{display.label(self.resolution)}'))

    def _apply_resolution_size(self) -> None:
        """Hauptfenster auf die gewählte Auflösung setzen (begrenzt auf den freien Bildschirm)."""
        self._resolution_tooltip()
        if self.resolution is None:
            return
        width, height = display.logical_size(self.resolution)
        screen = self.screen()
        if screen is not None:
            free = screen.availableGeometry()
            width, height = min(width, free.width()), min(height, free.height())
        width, height = max(width, self.minimumWidth()), max(height, self.minimumHeight())
        self.resize(width, height)
        if screen is not None:
            self.move(free.center() - QPoint(width // 2, height // 2))

    def choose_language(self, code):
        self.title_bar.btn_en.setChecked(language() == "en")
        self.title_bar.btn_de.setChecked(language() == "de")
        if code == language():
            return
        if any(not p.can_close() for p in self._pages.values() if hasattr(p, "can_close")) or ("work" in self._pages and self.work_page.busy()):
            MessageDialog(self, tr("HINWEIS"), tr("Bitte laufende Arbeiten zuerst abschließen.")).exec()
            return
        ask = MessageDialog(self, tr("SPRACHE ÄNDERN"), tr("Sprache wechseln und neu starten? Nicht gespeicherte Termine und nicht exportierte Bookmarks gehen dabei verloren."), [(tr("ABBRECHEN"), "back", False), (tr("JETZT NEU STARTEN"), "ok", True)])
        ask.exec()
        if ask.choice != 1:
            return
        try:
            save_language(code)
        except OSError as exc:
            MessageDialog(self, tr("HINWEIS"), str(exc)).exec()
            return
        if not self.restart():
            save_language(language())

    def choose_resolution(self) -> None:
        dlg = ResolutionDialog(self, self.resolution)
        if not dlg.exec() or dlg.selected == self.resolution:
            return
        try:
            display.save_resolution(dlg.selected)
        except OSError as exc:
            MessageDialog(self, tr('HINWEIS'), (tr('Die Auflösung konnte nicht gespeichert werden:\n') + f'{exc}')).exec()
            return
        self.resolution = dlg.selected
        self._resolution_tooltip()
        name = display.label(self.resolution)
        if self._pages.get("work") is not None and self.work_page.busy():
            MessageDialog(self, tr('AUFLÖSUNG GESPEICHERT'),
                          (tr('Neue Auflösung: ') + f'{name}' + tr('.\nLETZ_FETZ arbeitet gerade – die Auflösung gilt ab dem nächsten Start für alle Fenster.'))).exec()
            return
        ask = MessageDialog(self, tr('AUFLÖSUNG GESPEICHERT'),
                            (tr('Neue Auflösung: ') + f'{name}' + tr('.\nSie gilt nach einem Neustart für alle Fenster. Jetzt neu starten? Nicht gespeicherte Termine und nicht exportierte Bookmarks gehen dabei verloren.')),
                            [(tr('SPÄTER'), "back", False), (tr('JETZT NEU STARTEN'), "ok", True)])
        ask.exec()
        if ask.choice == 1:
            self.restart()

    def restart(self) -> bool:
        """Startet LETZ_FETZ mit denselben Startparametern neu und schließt diese Instanz."""
        env = QProcessEnvironment.systemEnvironment()
        for key, value in display.original_environment().items():
            if value is None:
                env.remove(key)
            else:
                env.insert(key, value)
        if getattr(sys, "frozen", False):
            arguments = sys.argv[1:]
        else:
            arguments = list(getattr(sys, "orig_argv", [sys.executable, *sys.argv])[1:])
        process = QProcess()
        process.setProgram(sys.executable)
        process.setArguments(arguments)
        process.setWorkingDirectory(os.getcwd())
        process.setProcessEnvironment(env)
        result = process.startDetached()             # PySide6: bool (ältere Bindungen: (bool, pid))
        started = result[0] if isinstance(result, tuple) else bool(result)
        if not started:
            MessageDialog(self, tr('HINWEIS'), tr('Neustart nicht möglich. Bitte LETZ_FETZ manuell neu starten.')).exec()
            return False
        self.close()
        return True

    # --- Navigation / Schließen ----------------------------------------------------------
    def close_button_clicked(self) -> None:
        """SCHLIESSEN: in einem Tool zurück zur Hauptansicht, nur auf der Hauptansicht beenden."""
        page = self.stack.currentWidget()
        if page is self.start_page:
            self.close()
        elif page is self._pages.get("work"):
            if self._pages.get("work") is not None and self.work_page.busy():
                MessageDialog(self, tr('BEARBEITUNG LÄUFT'),
                              tr('LETZ_FETZ arbeitet gerade. Die Rückkehr zur Hauptansicht ist nach Abschluss der Bearbeitung möglich.')).exec()
                return
            self.work_page._go_back()
        else:
            page.back.emit()

    def _show(self, page: QWidget, title: str) -> None:
        self.stack.setCurrentWidget(page)
        self.title_bar.set_title(title)

    def open_mode(self, mode: str) -> None:
        if mode == C.MODE_TERMIN:
            self._show(self.termin_page, (f'{C.APP_NAME}' + tr(' · TERMIN-TOOL')))
            return
        if mode == C.MODE_MASSEFFECT_CALC:
            self._show(self.calc_page, f"{C.APP_NAME} · CALCULATOR")
            return
        if mode == C.MODE_MASSEFFECT_TABLE:
            self._show(self.table_page, f"{C.APP_NAME} · TABLEVIEWER")
            return
        if mode == C.MODE_SHORTPROMPTS:
            self._show(self.shortprompts_page, f"{C.APP_NAME} · SHORTPROMPTS")
            return
        if mode == C.MODE_BOOKMARK:
            self._show(self.bookmark_page, f"{C.APP_NAME} · BOOKMARK_MANAGER")
            return
        if mode == C.MODE_MP4:
            self._show(self.mp4_page, f"{C.APP_NAME} · MP4 CONVERTER/MP3 TRIMMER")
            return
        if mode == C.MODE_BEDJ:
            self._show(self.bedj_page, f"{C.APP_NAME} · LETZ_BEDJ · {C.BEDJ_BADGE}")
            return
        self.work_page.set_mode(mode)
        self._show(self.work_page, f"{C.APP_NAME} · {MODE_TITLES[mode]}")

    def closeEvent(self, e):
        bedj = self._pages.get("bedj")
        if bedj is not None and not bedj.can_close():
            e.ignore()
            return
        mp4 = self._pages.get("mp4")
        if mp4 is not None and not mp4.can_close():
            MessageDialog(self, tr('AUDIOBEARBEITUNG LÄUFT'),
                          tr('Bitte laufende MP4-/MP3-Aufträge und Dateiauswahl abschließen oder die Audiovorschau stoppen.')).exec()
            e.ignore()
            return
        work = self._pages.get("work")
        if work is not None and work.busy():
            dlg = MessageDialog(self, tr('BEARBEITUNG LÄUFT'),
                                tr('LETZ_FETZ arbeitet gerade. Jetzt beenden?\nBereits fertige Bilder bleiben im Ordner LETZ_FETZ_DONE erhalten.'),
                                [(tr('WEITERARBEITEN'), "back", False), (tr('BEENDEN'), "close", True)])
            dlg.exec()
            if dlg.choice != 1:
                e.ignore()
                return
        self.closing = True
        if work is not None:
            work.shutdown()
        if "table" in self._pages:
            self.table_page.shutdown()
        if "bookmark" in self._pages:
            self.bookmark_page.shutdown()
        if mp4 is not None:
            mp4.shutdown()
        if bedj is not None:
            bedj.shutdown()
        e.accept()
