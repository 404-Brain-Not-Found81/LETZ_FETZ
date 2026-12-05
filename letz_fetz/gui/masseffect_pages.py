"""CALCULATOR und TABLEVIEWER als native LETZ_FETZ-Qt-Seiten."""
from __future__ import annotations
from .language import tr

from pathlib import Path
import random
import time

from PySide6.QtCore import QAbstractTableModel, QModelIndex, QPointF, QRectF, QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QGuiApplication, QTextLayout, QTextOption
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QCheckBox, QComboBox, QFileDialog, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPlainTextEdit, QScrollArea, QStyle,
    QStyledItemDelegate, QStyleOptionViewItem, QTableView, QVBoxLayout, QWidget,
)

from ..masseffect_calc import calculate, decimal_string, parse_decimal
from ..masseffect_table import TableData, load_table
from .dialogs import MessageDialog
from .frameless import MetalDialog
from .theme import Col, font
from .widgets import MetalButton, Plate, SectionLabel


INPUT_STYLE = """
QComboBox, QPlainTextEdit, QSpinBox {
    background: #0c0c0e; color: #ece7dd; border: 1px solid #3a3a40;
    padding: 5px 7px; selection-background-color: #ff7a1a;
}
QComboBox:focus, QPlainTextEdit:focus { border: 1px solid #ff7a1a; }
QComboBox::drop-down { border-left: 1px solid #3a3a40; width: 23px; background: #2c2c31; }
QComboBox QAbstractItemView { background: #141416; color: #ece7dd;
    selection-background-color: #ff7a1a; selection-color: #140a03; }
QTableView { background: #0c0c0e; color: #ece7dd; alternate-background-color: #121215;
    gridline-color: #27272b; border: 1px solid #39393d; }
QTableView::item:selected { background: #723511; color: #ffffff; }
QCheckBox { color: #ece7dd; background: transparent; padding: 3px; }
QCheckBox::indicator { width: 15px; height: 15px; }
"""


def _label(value: str, size: int = 13, *, bold: bool = False) -> QLabel:
    label = QLabel(value)
    label.setFont(font(size, QFont.Weight.Bold if bold else QFont.Weight.Medium))
    label.setStyleSheet(f"color: {Col.TEXT.name()}; background: transparent;")
    return label


def _btn(title: str, icon: str = "ok", primary: bool = False) -> MetalButton:
    return MetalButton(title, icon, variant="primary" if primary else "metal", height=37, font_px=11)


def _section_header(layout: QVBoxLayout, title: str, back_signal: Signal) -> None:
    nav = QHBoxLayout()
    back = _btn(tr('MENÜ'), "back")
    back.clicked.connect(back_signal.emit)
    nav.addWidget(back)
    nav.addSpacing(12)
    caption = _label(title, 22, bold=True)
    nav.addWidget(caption)
    nav.addStretch(1)
    layout.addLayout(nav)


class _CalculationStep(Plate):
    """Drei Eingabespalten, Ergebnisfeld und Aktionen pro Rechenschritt."""

    def __init__(self):
        super().__init__()
        body = QVBoxLayout(self)
        body.setContentsMargins(17, 15, 17, 18)
        body.setSpacing(12)
        heading = QHBoxLayout()
        self.title = _label(tr('RECHENSCHRITT'), 15, bold=True)
        heading.addWidget(self.title)
        heading.addStretch()
        heading.addWidget(_label(tr('AUTO-RECHNUNG BEI ÄNDERUNG'), 10))
        self.btn_remove = _btn(tr('ENTFERNEN'), "cancel")
        heading.addWidget(self.btn_remove)
        body.addLayout(heading)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(6)
        for index, title in enumerate((tr('ZWISCHENWERT / EINGABE A'), tr('RECHNUNGSART'), tr('EINGABE B'))):
            grid.addWidget(_label(title, 11, bold=True), 0, index)
            grid.setColumnStretch(index, 1)
        self.a = QPlainTextEdit()
        self.a.setPlaceholderText(tr('z. B. 999999999999999999...'))
        self.a.setFixedHeight(83)
        self.b = QPlainTextEdit()
        self.b.setPlaceholderText(tr('z. B. 123456789012345678...'))
        self.b.setFixedHeight(83)
        self.op = QComboBox()
        self.op.addItem("+ Addition", "add")
        self.op.addItem(tr('− Subtraktion'), "sub")
        self.op.addItem(tr('× Multiplikation'), "mul")
        self.op.addItem("÷ Division", "div")
        self.btn_copy = _btn(tr('ERGEBNIS KOPIEREN'), "file")
        middle = QVBoxLayout()
        middle.addWidget(self.op)
        middle.addWidget(self.btn_copy)
        middle.addStretch()
        grid.addWidget(self.a, 1, 0)
        grid.addLayout(middle, 1, 1)
        grid.addWidget(self.b, 1, 2)
        body.addLayout(grid)
        body.addWidget(_label(tr('ERGEBNIS'), 11, bold=True))
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFixedHeight(100)
        body.addWidget(self.output)
        self.status = _label("", 11)
        body.addWidget(self.status)

    def set_a(self, value: str, read_only: bool) -> None:
        self.a.blockSignals(True)
        if self.a.toPlainText() != value:
            self.a.setPlainText(value)
        self.a.setReadOnly(read_only)
        self.a.blockSignals(False)

    def set_result(self, value: str, message: str, ok: bool) -> None:
        if self.output.toPlainText() != value:
            self.output.setPlainText(value)
        self.status.setText(message)
        self.status.setStyleSheet(f"color: {('#79da9a' if ok else Col.ERROR.name())}; background: transparent;")


class MasseffectCalcPage(QWidget):
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(INPUT_STYLE)
        main = QVBoxLayout(self)
        main.setContentsMargins(25, 21, 25, 18)
        main.setSpacing(16)
        _section_header(main, "CALCULATOR", self.back)

        controls = QHBoxLayout()
        self.btn_add = _btn(tr('SCHRITT HINZUFÜGEN'), "both")
        self.btn_recalc = _btn(tr('ALLES NEU BERECHNEN'), "convert")
        self.btn_clear = _btn(tr('ALLES LEEREN'), "cancel")
        for button in (self.btn_add, self.btn_recalc, self.btn_clear):
            controls.addWidget(button)
        controls.addStretch()
        main.addLayout(controls)
        main.addWidget(_label(tr('BELIEBIG LANGE GANZZAHLEN  ·  +  −  ×  ÷  ·  DIVISION MIT QUOTIENT UND REST'), 11))

        scroller = QScrollArea()
        scroller.setWidgetResizable(True)
        scroller.setFrameShape(QScrollArea.Shape.NoFrame)
        self.steps_widget = QWidget()
        self.steps_layout = QVBoxLayout(self.steps_widget)
        self.steps_layout.setContentsMargins(0, 0, 0, 0)
        self.steps_layout.setSpacing(12)
        self.steps_layout.addStretch(1)
        scroller.setWidget(self.steps_widget)
        main.addWidget(scroller, 1)
        self.counter = _label(tr('SCHRITTE: 0'), 11, bold=True)
        main.addWidget(self.counter)

        self.steps: list[_CalculationStep] = []
        self._timer = QTimer(self)
        self._timer.setInterval(90)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.recalculate)
        self.btn_add.clicked.connect(self.add_step)
        self.btn_recalc.clicked.connect(self.recalculate)
        self.btn_clear.clicked.connect(self.clear)
        self.add_step()

    def add_step(self) -> None:
        step = _CalculationStep()
        step.a.textChanged.connect(self._timer.start)
        step.b.textChanged.connect(self._timer.start)
        step.op.currentIndexChanged.connect(lambda _index: self._timer.start())
        step.btn_remove.clicked.connect(lambda: self.remove_step(step))
        step.btn_copy.clicked.connect(lambda: self.copy_result(step))
        self.steps.append(step)
        self.steps_layout.insertWidget(len(self.steps) - 1, step)
        self._relabel()
        self.recalculate()

    def remove_step(self, step: _CalculationStep) -> None:
        self.steps.remove(step)
        self.steps_layout.removeWidget(step)
        step.deleteLater()
        self._relabel()
        self.recalculate()

    def _relabel(self) -> None:
        for index, step in enumerate(self.steps, start=1):
            step.title.setText((tr('RECHENSCHRITT ') + f'{index}'))
        self.counter.setText((tr('SCHRITTE: ') + f'{len(self.steps)}'))

    def recalculate(self) -> None:
        self._timer.stop()
        intermediate: int | None = None
        for index, step in enumerate(self.steps):
            if index:
                step.set_a(decimal_string(intermediate) if intermediate is not None else "", True)
            else:
                step.a.setReadOnly(False)
            try:
                if index and intermediate is None:
                    raise ValueError(tr('Eingabe ist leer.'))
                left = parse_decimal(step.a.toPlainText()) if index == 0 else intermediate
                right = parse_decimal(step.b.toPlainText())
                result, intermediate = calculate(step.op.currentData(), left, right)
                step.set_result(result, tr('OK: berechnet.'), True)
            except (ValueError, ArithmeticError) as exc:
                intermediate = None
                step.set_result("", (tr('FEHLER: ') + f'{exc}'), False)

    def clear(self) -> None:
        self._timer.stop()
        for step in self.steps:
            self.steps_layout.removeWidget(step)
            step.deleteLater()
        self.steps.clear()
        self.add_step()

    def copy_result(self, step: _CalculationStep) -> None:
        clipboard = QGuiApplication.clipboard()
        if clipboard is None:
            step.status.setText(tr('FEHLER: Zwischenablage nicht verfügbar.'))
            return
        clipboard.setText(step.output.toPlainText())
        step.status.setText(tr('OK: Ergebnis in die Zwischenablage kopiert.'))


class _PagedTableModel(QAbstractTableModel):
    """Nur die aktuelle Seite wird von Qt angefordert; keine Zell-Widgets/Indizes."""

    def __init__(self):
        super().__init__()
        self.headers: list[str] = []
        self.rows: list[list[str]] = []
        self.page = 1
        self.per_page = 100

    @property
    def pages(self) -> int:
        return (len(self.rows) + self.per_page - 1) // self.per_page

    def replace(self, data: TableData) -> None:
        self.beginResetModel()
        self.headers, self.rows, self.page = data.headers, data.rows, 1
        self.endResetModel()

    def go(self, page: int) -> None:
        if not self.rows:
            return
        self.beginResetModel()
        self.page = min(self.pages, max(1, page))
        self.endResetModel()

    def set_per_page(self, amount: int) -> None:
        self.beginResetModel()
        self.per_page = amount
        self.page = 1
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return max(0, min(self.per_page, len(self.rows) - (self.page - 1) * self.per_page))

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and index.isValid():
            return self.rows[(self.page - 1) * self.per_page + index.row()][index.column()]
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal and 0 <= section < len(self.headers):
                return self.headers[section]
            if orientation == Qt.Orientation.Vertical:
                return str((self.page - 1) * self.per_page + section + 1)
        return None


_CELL_PAD_X = 7
_CELL_PAD_Y = 4
_CELL_TEXT = QColor("#ece7dd")              # wie QTableView-Stylesheet
_CELL_TEXT_SELECTED = QColor("#ffffff")     # wie QTableView::item:selected


_WORD_WRAP = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap


def _wrapped_layout(text: str, cell_font: QFont, width: float) -> tuple[QTextLayout, float]:
    """Bricht an Wortgrenzen um, überlange Wörter notfalls an beliebiger Stelle."""
    layout = QTextLayout(text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\u2028"), cell_font)
    option = QTextOption()
    option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
    layout.setTextOption(option)
    layout.beginLayout()
    height = 0.0
    while True:
        line = layout.createLine()
        if not line.isValid():
            break
        line.setLineWidth(width)
        line.setPosition(QPointF(0.0, height))
        height += line.height()
    layout.endLayout()
    return layout, height


def _word_wrap_rect(metrics: QFontMetricsF, text: str, width: float) -> QRectF | None:
    """Wortumbruch vollständig in Qt (C++). None, wenn ein einzelnes Wort breiter als die Spalte ist."""
    rect = metrics.boundingRect(QRectF(0.0, 0.0, width, 1.0e9), _WORD_WRAP, text)
    return rect if rect.width() <= width + 0.5 else None


def _text_height(metrics: QFontMetricsF, cell_font: QFont, text: str, width: float) -> float:
    """Höhe des vollständig umbrochenen Wertes in der Breite width."""
    if "\n" not in text and "\r" not in text and metrics.horizontalAdvance(text) <= width:
        return metrics.height()                     # passt in eine Zeile
    rect = _word_wrap_rect(metrics, text, width)
    if rect is not None:
        return max(metrics.height(), rect.height())
    return max(metrics.height(), _wrapped_layout(text, cell_font, width)[1])


class _WrapDelegate(QStyledItemDelegate):
    """Zellen zeigen jeden Wert vollständig und mehrzeilig in der aktuellen Spaltenbreite."""

    def paint(self, painter, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        text = opt.text
        opt.text = ""
        widget = opt.widget
        style = widget.style() if widget is not None else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, widget)
        if not text:
            return
        rect = QRectF(opt.rect).adjusted(_CELL_PAD_X, _CELL_PAD_Y, -_CELL_PAD_X, -_CELL_PAD_Y)
        width = max(1.0, rect.width())
        selected = bool(opt.state & QStyle.StateFlag.State_Selected)
        painter.save()
        painter.setClipRect(opt.rect)
        painter.setFont(opt.font)
        painter.setPen(_CELL_TEXT_SELECTED if selected else _CELL_TEXT)
        if _word_wrap_rect(QFontMetricsF(opt.font), text, width) is not None:
            painter.drawText(QRectF(rect.left(), rect.top(), width, 1.0e9), _WORD_WRAP, text)
        else:                                       # überlanges Wort: auch innerhalb umbrechen
            _wrapped_layout(text, opt.font, width)[0].draw(painter, rect.topLeft())
        painter.restore()

    def sizeHint(self, option, index):
        text = index.data(Qt.ItemDataRole.DisplayRole) or ""
        width = max(1.0, float(option.rect.width() - 2 * _CELL_PAD_X))
        height = _text_height(QFontMetricsF(option.font), option.font, text, width)
        return QSize(int(width) + 2 * _CELL_PAD_X, int(height + 0.999) + 2 * _CELL_PAD_Y)


class _TableLoader(QThread):
    loaded = Signal(object, str)

    def __init__(self, path: str, parent=None):
        super().__init__(parent)
        self.path = path

    def run(self) -> None:
        try:
            self.loaded.emit(load_table(self.path), "")
        except Exception as exc:
            self.loaded.emit(None, str(exc))


class _HitDialog(MetalDialog):
    def __init__(self, parent: QWidget, line: int, text: str):
        super().__init__(parent, (tr('TREFFER: ZEILE ') + f'{line}'))
        self.resize(610, 405)
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(_label((tr('DATENSATZ ') + f'{line}'), 15, bold=True))
        detail = QPlainTextEdit(text)
        detail.setReadOnly(True)
        layout.addWidget(detail, 1)
        controls = QHBoxLayout()
        controls.addStretch()
        self.btn_jump = _btn(tr('ZUM DATENSATZ'), "convert", primary=True)
        close = _btn(tr('SCHLIESSEN'), "cancel")
        controls.addWidget(self.btn_jump)
        controls.addWidget(close)
        layout.addLayout(controls)
        self.btn_jump.clicked.connect(self.accept)
        close.clicked.connect(self.reject)


class MasseffectTablePage(QWidget):
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(INPUT_STYLE)
        self._loader: _TableLoader | None = None
        from .file_drop import FileDrop
        self._file_drop = FileDrop(self, (".csv", ".txt"), lambda paths, _: self.load_file_path(paths[0]), lambda: self._loader is None)
        self.filename = "keine"
        self.delimiter_name = "-"
        self.model = _PagedTableModel()
        main = QVBoxLayout(self)
        main.setContentsMargins(25, 21, 25, 18)
        main.setSpacing(12)

        _section_header(main, "TABLEVIEWER", self.back)
        action = QHBoxLayout()
        self.btn_file = _btn(tr('DATEI WÄHLEN'), "folder", primary=True)
        self.btn_file.clicked.connect(self.choose_file)
        action.addWidget(self.btn_file)
        action.addWidget(SectionLabel(tr('LOKALE CSV-/TXT-TABELLEN')))
        action.addStretch()
        main.addLayout(action)

        self.meta = _label(tr('DATEI: keine  ·  TRENNZEICHEN: -  ·  ZEILEN: 0  ·  SPALTEN: 0  ·  DATENSÄTZE: 0  ·  SEITEN: 0'), 11)
        self.meta.setTextFormat(Qt.TextFormat.PlainText)
        self.meta.setWordWrap(True)
        main.addWidget(self.meta)
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(tr('Suche in der gesamten Tabelle …'))
        self.search_input.returnPressed.connect(self.search)
        self.btn_search = _btn(tr('SUCHEN'), "search")
        self.btn_search.clicked.connect(self.search)
        toolbar.addWidget(self.search_input, 2)
        toolbar.addWidget(self.btn_search)
        toolbar.addWidget(_label(tr('PRO SEITE'), 11))
        self.per_page = QComboBox()
        for value in (25, 50, 100, 250, 500):
            self.per_page.addItem(str(value), value)
        self.per_page.setCurrentIndex(2)
        self.per_page.currentIndexChanged.connect(self.change_page_size)
        toolbar.addWidget(self.per_page)
        self.goto_input = QLineEdit()
        self.goto_input.setPlaceholderText(tr('Seite'))
        self.goto_input.setFixedWidth(74)
        self.goto_input.returnPressed.connect(self.goto_input_page)
        self.btn_go = _btn(tr('GEHE'), "convert")
        self.btn_go.clicked.connect(self.goto_input_page)
        toolbar.addWidget(self.goto_input)
        toolbar.addWidget(self.btn_go)
        main.addLayout(toolbar)

        self.accordion = MetalButton(tr('SPALTEN EIN-/AUSBLENDEN'), "down", checkable=True,
                                     height=38, font_px=11)
        self.accordion.setChecked(True)
        accordion_row = QHBoxLayout()
        accordion_row.addWidget(self.accordion)
        accordion_row.addStretch()
        main.addLayout(accordion_row)
        self.columns_scroll = QScrollArea()
        self.columns_scroll.setWidgetResizable(True)
        self.columns_scroll.setMaximumHeight(130)
        self.columns_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self.columns_host = QWidget()
        self.columns_layout = QGridLayout(self.columns_host)
        self.columns_scroll.setWidget(self.columns_host)
        self.accordion.toggled.connect(self._toggle_columns)
        main.addWidget(self.columns_scroll)

        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        # Werte vollständig und mehrzeilig, Spalten füllen die Breite: keine Scrollbalken.
        self.table.setItemDelegate(_WrapDelegate(self.table))
        self.table.setWordWrap(True)
        self.table.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.table.verticalScrollBar().setSingleStep(24)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(25)
        header = self.table.horizontalHeader()
        header.setMinimumSectionSize(1)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                                   | Qt.TextFlag.TextWordWrap)
        header.setTextElideMode(Qt.TextElideMode.ElideNone)
        self._fit_generation = 0
        self._fit_state: dict | None = None
        self._scroll_target: int | None = None
        self._fit_timer = QTimer(self)
        self._fit_timer.setSingleShot(True)
        self._fit_timer.setInterval(30)          # bündelt Größenänderungen beim Ziehen
        self._fit_timer.timeout.connect(self._fit_rows)
        header.sectionResized.connect(lambda *_args: self._fit_timer.start())
        self.model.modelReset.connect(self._fit_timer.start)
        main.addWidget(self.table, 1)

        pager = QHBoxLayout()
        self.btn_first = _btn(tr('ERSTE SEITE'), "back")
        self.btn_prev = _btn(tr('VORHERIGE'), "back")
        self.btn_next = _btn(tr('NÄCHSTE'), "convert")
        self.btn_last = _btn(tr('LETZTE SEITE'), "convert")
        self.btn_rand = _btn(tr('ZUFÄLLIGE SEITE'), "both")
        self.page_label = _label(tr('SEITE 0 / 0'), 11, bold=True)
        self.btn_top = _btn(tr('SEITENANFANG'), "up")
        self.btn_bottom = _btn(tr('SEITENENDE'), "down")
        for button in (self.btn_first, self.btn_prev, self.btn_next, self.btn_last, self.btn_rand):
            pager.addWidget(button)
        pager.addWidget(self.page_label)
        pager.addStretch()
        main.addLayout(pager)
        scroll_buttons = QHBoxLayout()
        scroll_buttons.addStretch()
        scroll_buttons.addWidget(self.btn_top)
        scroll_buttons.addWidget(self.btn_bottom)
        main.addLayout(scroll_buttons)
        self.btn_first.clicked.connect(lambda: self.go_page(1))
        self.btn_prev.clicked.connect(lambda: self.go_page(self.model.page - 1))
        self.btn_next.clicked.connect(lambda: self.go_page(self.model.page + 1))
        self.btn_last.clicked.connect(lambda: self.go_page(self.model.pages))
        self.btn_rand.clicked.connect(lambda: self.go_page(random.randint(1, self.model.pages)) if self.model.pages else None)
        self.btn_top.clicked.connect(lambda: self.table.scrollToTop())
        self.btn_bottom.clicked.connect(lambda: self.table.scrollToBottom())
        self._refresh_labels()

    def _fit_rows(self) -> None:
        """Startet die Anpassung der Zeilenhöhen an den umbrochenen Inhalt der aktuellen Seite.

        Gerechnet wird direkt auf den Seitendaten, jedes Mal vollständig neu (ohne Cache), in
        Zeitscheiben von höchstens 12 ms: sichtbare Zeilen zuerst, die Oberfläche blockiert nie.
        """
        self._fit_generation += 1
        count = self.model.rowCount()
        if not count:
            return
        top = max(0, self.table.rowAt(0))
        cell_font = self.table.font()
        self._fit_state = {
            "generation": self._fit_generation,
            "font": cell_font,
            "metrics": QFontMetricsF(cell_font),
            "columns": [(column, max(1.0, float(self.table.columnWidth(column) - 2 * _CELL_PAD_X)))
                        for column in range(self.model.columnCount()) if not self.table.isColumnHidden(column)],
            "first": (self.model.page - 1) * self.model.per_page,
            "order": [*range(top, count), *range(0, top)],
            "position": 0,
        }
        self._fit_step(self._fit_generation)

    def _fit_step(self, generation: int) -> None:
        state = self._fit_state
        if state is None or generation != self._fit_generation or state["generation"] != generation:
            return                                      # veraltet: Seite oder Breite hat sich geändert
        header = self.table.verticalHeader()
        bar = self.table.verticalScrollBar()
        anchor = self.table.rowAt(0)
        shift = header.sectionPosition(anchor) - bar.value() if anchor >= 0 else 0
        metrics, cell_font, columns = state["metrics"], state["font"], state["columns"]
        rows, first, order = self.model.rows, state["first"], state["order"]
        index = state["position"]
        deadline = time.perf_counter() + 0.012
        self.table.setUpdatesEnabled(False)
        try:
            while index < len(order):
                offset = order[index]
                index += 1
                height = metrics.height()
                row = rows[first + offset]
                for column, width in columns:
                    text = row[column]
                    if text:
                        height = max(height, _text_height(metrics, cell_font, text, width))
                header.resizeSection(offset, int(height + 0.999) + 2 * _CELL_PAD_Y)
                if time.perf_counter() >= deadline:
                    break
            if anchor >= 0:                             # sichtbaren Bereich an seiner Stelle halten
                self.table.updateGeometries()
                bar.setValue(header.sectionPosition(anchor) - shift)
        finally:
            self.table.setUpdatesEnabled(True)
        state["position"] = index
        if index < len(order):
            QTimer.singleShot(0, lambda: self._fit_step(generation))
            return
        self._fit_state = None
        if self._scroll_target is not None:
            target, self._scroll_target = self._scroll_target, None
            if target < self.model.rowCount():
                self.table.scrollTo(self.model.index(target, 0), QAbstractItemView.ScrollHint.PositionAtCenter)

    def _toggle_columns(self, opened: bool) -> None:
        self.columns_scroll.setVisible(opened)
        self.accordion.set_icon("down" if opened else "convert")

    def choose_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr('CSV-/TXT-DATEI WÄHLEN'), "", tr('Tabellen (*.csv *.txt);;Alle Dateien (*)'))
        if path:
            self.load_file_path(path)

    def load_file_path(self, path: str) -> None:
        if self._loader is not None:
            return
        self.btn_file.setEnabled(False)
        self.meta.setText((tr('LADE DATEI: ') + f'{Path(path).name}' + ' …'))
        self._loader = _TableLoader(path, self)
        self._loader.loaded.connect(lambda data, error: self._loaded(path, data, error))
        self._loader.finished.connect(self._load_finished)
        self._loader.start()

    def _load_finished(self) -> None:
        if self._loader is not None:
            self._loader.deleteLater()
            self._loader = None
        self.btn_file.setEnabled(True)

    def _loaded(self, path: str, data: TableData | None, error: str) -> None:
        if data is None:
            self._refresh_labels()
            MessageDialog(self, tr('DATEI KONNTE NICHT GELADEN WERDEN'), error).exec()
            return
        self.install_data(data, Path(path).name)

    def install_data(self, data: TableData, filename: str = "keine") -> None:
        """Setzt die aktuellen Tabellendaten; beim Laden wird nichts persistent gespeichert."""
        self.filename = filename
        self.delimiter_name = data.delimiter_name
        self.model.replace(data)
        self._rebuild_columns()
        self._refresh_labels()

    def _rebuild_columns(self) -> None:
        while self.columns_layout.count():
            item = self.columns_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for index, heading in enumerate(self.model.headers):
            self.table.setColumnHidden(index, False)
            check = QCheckBox(heading)
            check.setChecked(True)
            check.setToolTip(heading)
            check.toggled.connect(lambda checked, col=index: self.table.setColumnHidden(col, not checked))
            self.columns_layout.addWidget(check, index // 4, index % 4)

    def _refresh_labels(self) -> None:
        rows, cols, pages = len(self.model.rows), len(self.model.headers), self.model.pages
        self.meta.setText((tr('DATEI: ') + f'{self.filename}' + tr('  ·  TRENNZEICHEN: ') + f'{self.delimiter_name}' + tr('  ·  ZEILEN: ') + f'{rows}' + tr('  ·  SPALTEN: ') + f'{cols}' + tr('  ·  DATENSÄTZE: ') + f'{rows}' + tr('  ·  SEITEN: ') + f'{pages}'))
        self.page_label.setText((tr('SEITE ') + f'{(self.model.page if rows else 0)}' + ' / ' + f'{pages}'))
        for button in (self.btn_first, self.btn_prev):
            button.setEnabled(bool(rows) and self.model.page > 1)
        for button in (self.btn_next, self.btn_last):
            button.setEnabled(bool(rows) and self.model.page < pages)
        self.btn_rand.setEnabled(bool(rows))
        self.btn_go.setEnabled(bool(rows))
        self.btn_top.setEnabled(bool(rows))
        self.btn_bottom.setEnabled(bool(rows))
        self.btn_search.setEnabled(bool(rows))

    def change_page_size(self) -> None:
        self.model.set_per_page(int(self.per_page.currentData()))
        self._refresh_labels()

    def go_page(self, page: int) -> None:
        self.model.go(page)
        self.table.scrollToTop()
        self._refresh_labels()

    def goto_input_page(self) -> None:
        try:
            self.go_page(int(self.goto_input.text()))
        except ValueError:
            pass

    def search(self) -> None:
        query = self.search_input.text().strip()
        if not query or not self.model.rows:
            return
        needle = query.lower()
        for index, row in enumerate(self.model.rows):
            if needle in " ".join(row).lower():
                detail = "\n".join(f"{name}: {value}" for name, value in zip(self.model.headers, row))
                dialog = _HitDialog(self, index + 1, detail)
                if dialog.exec():
                    self.jump_to_record(index)
                return
        MessageDialog(self, tr('KEIN TREFFER'), (tr('In der gesamten Tabelle keine Übereinstimmung für: ') + f'{query}')).exec()

    def jump_to_record(self, index: int) -> None:
        self.go_page(index // self.model.per_page + 1)
        page_row = index % self.model.per_page
        row_index = self.model.index(page_row, 0)
        self.table.selectRow(page_row)
        self.table.scrollTo(row_index, QAbstractItemView.ScrollHint.PositionAtCenter)
        self._scroll_target = page_row      # nach Anpassung der Zeilenhöhen erneut zentrieren
        QTimer.singleShot(2000, self.table.clearSelection)

    def shutdown(self) -> None:
        if self._loader is not None and self._loader.isRunning():
            self._loader.wait()
