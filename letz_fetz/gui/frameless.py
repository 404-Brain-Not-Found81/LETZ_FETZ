"""Rahmenlose Fenster mit eigener Titelleiste: (AUFLÖSUNG ·) MIN · VOLLBILD · SCHLIESSEN."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QKeySequence, QPainter, QPen, QRadialGradient, QShortcut
from PySide6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QWidget

from . import icons
from .theme import Col, alpha, font, paint_engraved_text, paint_metal, paint_rivet
from .widgets import MetalButton
from .language import tr, language


class TitleBar(QWidget):
    HEIGHT = 46

    def __init__(self, window: QWidget, title: str, resolution_button: bool = False):
        super().__init__(window)
        self._window = window
        self._title = title
        self.setFixedHeight(self.HEIGHT)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(52, 7, 8, 7)
        lay.setSpacing(6)
        lay.addStretch(1)
        kw = dict(height=32, icon_size=14, font_px=11)
        self.btn_res = self.btn_en = self.btn_de = None
        if resolution_button:
            self.btn_en = MetalButton("", "flag_en", self, min_width=44, checkable=True, **kw)
            self.btn_de = MetalButton("", "flag_de", self, min_width=44, checkable=True, **kw)
            self.btn_en.setChecked(language() == "en")
            self.btn_de.setChecked(language() == "de")
            self.btn_en.setToolTip("English")
            self.btn_de.setToolTip("Deutsch")
            self.btn_en.setAccessibleName("English")
            self.btn_de.setAccessibleName("Deutsch")
            self.btn_res = MetalButton(tr('AUFLÖSUNG'), "resolution", self, **kw)
            self.btn_res.setToolTip(tr('Auflösung der Ansicht wählen'))
        self.btn_min = MetalButton("MIN", "minimize", self, **kw)
        self.btn_full = MetalButton(tr('VOLLBILD'), "fullscreen", self, min_width=120, **kw)
        self.btn_close = MetalButton(tr('SCHLIESSEN'), "close", self, variant="danger", **kw)
        self.btn_min.setToolTip(tr('Fenster minimieren'))
        self.btn_full.setToolTip(tr('Vollbild ein/aus (F11)'))
        self.btn_close.setToolTip(tr('Fenster schließen'))
        for b in self._buttons():
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            lay.addWidget(b)

    def _buttons(self) -> list[MetalButton]:
        return [b for b in (self.btn_en, self.btn_de, self.btn_res, self.btn_min, self.btn_full, self.btn_close) if b is not None]

    def set_title(self, title: str) -> None:
        self._title = title
        self.update()

    def sync_state(self, fullscreen: bool) -> None:
        self.btn_full.setText(tr('FENSTER') if fullscreen else tr('VOLLBILD'))
        self.btn_full.set_icon("restore" if fullscreen else "fullscreen")
        self.btn_full.setToolTip(tr('Vollbild verlassen (F11 / Esc)') if fullscreen else tr('Vollbild ein/aus (F11)'))

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and not self._window.isFullScreen():
            handle = self._window.windowHandle()
            if handle is not None:
                handle.startSystemMove()
        super().mousePressEvent(e)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._window.toggle_fullscreen()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        paint_metal(p, r, QColor("#34343a"), QColor("#202024"), QColor("#141417"), 1.0)
        p.fillRect(QRectF(r.left(), r.bottom() - 1.5, r.width(), 2), Col.ORANGE)
        badge = QRectF(10, 8, 30, 30)
        p.fillRect(badge, QColor("#0b0b0c"))
        p.setPen(QPen(Col.ORANGE, 1))
        p.drawRect(badge)
        icons.paint_icon(p, "bolt", badge.adjusted(5, 5, -5, -5), Col.ORANGE)
        title_r = QRectF(52, 0, max(0, self.width() - 52 - self._buttons_width() - 16), r.height())
        paint_engraved_text(p, title_r, self._title, font(15, QFont.Weight.Bold, 2.4), Col.TEXT,
                            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        p.end()

    def _buttons_width(self) -> int:
        buttons = self._buttons()
        return sum(b.width() for b in buttons) + 6 * (len(buttons) - 1) + 8


class _FrameMixin:
    """Gemeinsame Logik: Titelleiste, Kantenziehen, Vollbild, Hintergrund."""

    MARGIN = 6

    def _setup_frame(self, title: str, resolution_button: bool = False) -> None:
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(self.MARGIN, self.MARGIN, self.MARGIN, self.MARGIN)
        outer.setSpacing(0)
        self.title_bar = TitleBar(self, title, resolution_button)
        outer.addWidget(self.title_bar)
        self.body = QWidget(self)
        self.body.setMouseTracking(True)
        outer.addWidget(self.body, 1)
        self._outer = outer
        self.title_bar.btn_min.clicked.connect(self.minimize_window)
        self.title_bar.btn_full.clicked.connect(self.toggle_fullscreen)
        self.title_bar.btn_close.clicked.connect(self.close_button_clicked)
        QShortcut(QKeySequence(Qt.Key.Key_F11), self, activated=self.toggle_fullscreen)
        self.setWindowTitle(title)
        self.setWindowIcon(icons.app_icon())

    # --- Fensterzustände ---------------------------------------------------------
    def close_button_clicked(self) -> None:
        """SCHLIESSEN in der Titelleiste; das Hauptfenster überschreibt dies (Rückkehr ins Menü)."""
        self.close()

    def minimize_window(self) -> None:
        owner = self.parentWidget()
        if isinstance(self, QDialog) and owner is not None:
            owner.window().showMinimized()          # modaler Dialog: mit dem Hauptfenster minimieren
        else:
            self.showMinimized()

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _frame_change(self, e) -> None:
        if e.type() == QEvent.Type.WindowStateChange:
            fs = self.isFullScreen()
            self.title_bar.sync_state(fs)
            m = 0 if fs else self.MARGIN
            self._outer.setContentsMargins(m, m, m, m)

    def _frame_key(self, e) -> bool:
        if e.key() == Qt.Key.Key_Escape and self.isFullScreen():
            self.showNormal()
            return True
        return False

    # --- Größe ziehen an den Kanten ---------------------------------------------
    def _edges_at(self, pos) -> Qt.Edge:
        if self.isFullScreen():
            return Qt.Edge(0)
        m = self.MARGIN + 2
        x, y, w, h = pos.x(), pos.y(), self.width(), self.height()
        edges = Qt.Edge(0)
        if x <= m:
            edges |= Qt.Edge.LeftEdge
        if x >= w - m:
            edges |= Qt.Edge.RightEdge
        if y <= m:
            edges |= Qt.Edge.TopEdge
        if y >= h - m:
            edges |= Qt.Edge.BottomEdge
        return edges

    def _cursor_for(self, edges: Qt.Edge):
        E = Qt.Edge
        if edges in (E.LeftEdge | E.TopEdge, E.RightEdge | E.BottomEdge):
            return Qt.CursorShape.SizeFDiagCursor
        if edges in (E.RightEdge | E.TopEdge, E.LeftEdge | E.BottomEdge):
            return Qt.CursorShape.SizeBDiagCursor
        if edges & (E.LeftEdge | E.RightEdge):
            return Qt.CursorShape.SizeHorCursor
        if edges & (E.TopEdge | E.BottomEdge):
            return Qt.CursorShape.SizeVerCursor
        return None

    def _frame_move(self, e) -> None:
        if e.buttons() == Qt.MouseButton.NoButton:
            shape = self._cursor_for(self._edges_at(e.position().toPoint()))
            if shape is None:
                self.unsetCursor()
            else:
                self.setCursor(shape)

    def _frame_press(self, e) -> bool:
        if e.button() == Qt.MouseButton.LeftButton:
            edges = self._edges_at(e.position().toPoint())
            if edges != Qt.Edge(0) and self.windowHandle() is not None:
                self.windowHandle().startSystemResize(edges)
                return True
        return False

    # --- Hintergrund -------------------------------------------------------------
    def _frame_paint(self) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        p.fillRect(r, Col.BG0)
        paint_metal(p, r, QColor("#141416"), QColor("#0f0f11"), QColor("#09090a"), 0.55)
        vg = QRadialGradient(r.center(), max(r.width(), r.height()) * 0.75)
        vg.setColorAt(0.0, QColor(255, 140, 60, 10))
        vg.setColorAt(0.6, QColor(0, 0, 0, 0))
        vg.setColorAt(1.0, QColor(0, 0, 0, 150))
        p.fillRect(r, vg)
        if not self.isFullScreen():
            p.setPen(QPen(QColor("#000000"), 1))
            p.drawRect(r.adjusted(0.5, 0.5, -0.5, -0.5))
            p.setPen(QPen(alpha(Col.ORANGE, 150), 1))
            p.drawRect(r.adjusted(1.5, 1.5, -1.5, -1.5))
            p.setPen(QPen(QColor("#2b2b30"), 1))
            p.drawRect(r.adjusted(2.5, 2.5, -2.5, -2.5))
            for pt in (QPointF(r.left() + 3, r.bottom() - 3), QPointF(r.right() - 3, r.bottom() - 3)):
                paint_rivet(p, pt, 1.6)
        p.end()


class MetalWindow(QWidget, _FrameMixin):
    def __init__(self, title: str, resolution_button: bool = False):
        super().__init__(None)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowMinMaxButtonsHint | Qt.WindowType.WindowSystemMenuHint)
        self._setup_frame(title, resolution_button)

    def changeEvent(self, e):
        self._frame_change(e)
        super().changeEvent(e)

    def keyPressEvent(self, e):
        if not self._frame_key(e):
            super().keyPressEvent(e)

    def mouseMoveEvent(self, e):
        self._frame_move(e)
        super().mouseMoveEvent(e)

    def mousePressEvent(self, e):
        if not self._frame_press(e):
            super().mousePressEvent(e)

    def paintEvent(self, _e):
        self._frame_paint()


class MetalDialog(QDialog, _FrameMixin):
    def __init__(self, parent: QWidget | None, title: str):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setModal(True)
        self._setup_frame(title)

    def changeEvent(self, e):
        self._frame_change(e)
        super().changeEvent(e)

    def keyPressEvent(self, e):
        if not self._frame_key(e):
            super().keyPressEvent(e)

    def mouseMoveEvent(self, e):
        self._frame_move(e)
        super().mouseMoveEvent(e)

    def mousePressEvent(self, e):
        if not self._frame_press(e):
            super().mousePressEvent(e)

    def paintEvent(self, _e):
        self._frame_paint()
