"""Eigene, animierte Bedienelemente im Metall-Design (alle Buttons eckig)."""
from __future__ import annotations
from .language import tr

from PySide6.QtCore import (QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer,
                            QVariantAnimation)
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath,
                           QPen)
from PySide6.QtWidgets import QAbstractButton, QFrame, QSizePolicy, QStyle, QStyledItemDelegate, QWidget

from . import icons
from .theme import (Col, alpha, font, mix, orange_gradient, paint_engraved_text, paint_metal,
                    paint_rivet, paint_rivets)


def _anim(owner, ms: int, on_value, curve=QEasingCurve.Type.OutCubic) -> QVariantAnimation:
    a = QVariantAnimation(owner)
    a.setDuration(ms)
    a.setEasingCurve(curve)
    a.valueChanged.connect(on_value)
    return a


class _Animated:
    """Gemeinsame Hover-/Druck-/Glanz-Animationen."""

    def _init_anim(self) -> None:
        self._hover = 0.0
        self._press = 0.0
        self._sheen = -1.0
        self._hover_anim = _anim(self, 220, self._set_hover)
        self._press_anim = _anim(self, 260, self._set_press)
        self._sheen_anim = _anim(self, 720, self._set_sheen, QEasingCurve.Type.InOutQuad)
        self._sheen_anim.finished.connect(lambda: self._set_sheen(-1.0))

    def _set_hover(self, v): self._hover = float(v); self.update()
    def _set_press(self, v): self._press = float(v); self.update()
    def _set_sheen(self, v): self._sheen = float(v); self.update()

    def _go(self, anim: QVariantAnimation, start: float, end: float) -> None:
        anim.stop()
        anim.setStartValue(start)
        anim.setEndValue(end)
        anim.start()

    def _anim_enter(self) -> None:
        if self.isEnabled():
            self._go(self._hover_anim, self._hover, 1.0)
            self._go(self._sheen_anim, 0.0, 1.0)

    def _anim_leave(self) -> None:
        self._go(self._hover_anim, self._hover, 0.0)

    def _anim_press(self) -> None:
        self._go(self._press_anim, 1.0, 0.0)

    def _kbd_focus(self) -> bool:
        """Fokusrahmen nur bei Tastaturbedienung (Tab), nicht nach Mausklick/Start."""
        return self.hasFocus() and getattr(self, "_tab_focus", False)

    def _focus_in(self, e) -> None:
        self._tab_focus = e.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason)
        self.update()

    def _focus_out(self) -> None:
        self._tab_focus = False
        self.update()

    def _paint_sheen(self, p: QPainter, r: QRectF) -> None:
        if self._sheen < 0:
            return
        x = r.left() - r.width() * 0.6 + (r.width() * 2.2) * self._sheen
        g = QLinearGradient(QPointF(x - 40, r.top()), QPointF(x + 40, r.bottom()))
        g.setColorAt(0.0, QColor(255, 255, 255, 0))
        g.setColorAt(0.5, QColor(255, 255, 255, 46))
        g.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.fillRect(r, g)


class MetalButton(QAbstractButton, _Animated):
    """Eckiger, animierter Button mit Symbol + Beschriftung.

    variant: "metal" (Standard), "primary" (Orange, pulsierend), "danger" (Schließen)
    """

    def __init__(self, text: str, icon: str, parent: QWidget | None = None, *, variant: str = "metal",
                 height: int = 40, icon_size: int = 18, font_px: int = 14, checkable: bool = False,
                 min_width: int = 0, rivets: bool = False, align_left: bool = False):
        super().__init__(parent)
        self.setText(text)
        self._icon = icon
        self._variant = variant
        self._icon_size = icon_size
        self._font = font(font_px, QFont.Weight.Bold, 1.2)
        self._rivets = rivets
        self._min_width = min_width
        self._align_left = align_left
        self.setCheckable(checkable)
        self.setFixedHeight(height)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self._init_anim()
        self._pulse = 0.0
        self._pulse_anim = None
        if variant == "primary":
            self._pulse_anim = _anim(self, 1600, self._set_pulse, QEasingCurve.Type.InOutSine)
            self._pulse_anim.setStartValue(0.0)
            self._pulse_anim.setKeyValueAt(0.5, 1.0)
            self._pulse_anim.setEndValue(0.0)
            self._pulse_anim.setLoopCount(-1)
            self._pulse_anim.start()

    def _set_pulse(self, v): self._pulse = float(v); self.update()

    def set_icon(self, name: str) -> None:
        self._icon = name
        self.update()

    def sizeHint(self) -> QSize:
        fm = QFontMetrics(self._font)
        w = fm.horizontalAdvance(self.text()) + self._icon_size + 44
        return QSize(max(w, self._min_width), self.height())

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def enterEvent(self, e):
        self._anim_enter()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._anim_leave()
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._anim_press()
        super().mousePressEvent(e)

    def focusInEvent(self, e):
        self._focus_in(e)
        super().focusInEvent(e)

    def focusOutEvent(self, e):
        self._focus_out()
        super().focusOutEvent(e)

    def changeEvent(self, e):
        super().changeEvent(e)
        if not self.isEnabled():
            self._hover = 0.0

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        on = self.isEnabled()
        lit = self._variant == "primary" or self.isChecked()
        h = self._hover if on else 0.0

        # Fläche
        if lit and on:
            p.fillRect(r, orange_gradient(r))
            paint_metal(p, QRectF(r), QColor(0, 0, 0, 0), QColor(0, 0, 0, 0), QColor(0, 0, 0, 0), 0.55)
            p.fillRect(r, QColor(255, 255, 255, round(36 * h + 50 * self._pulse * (self._variant == "primary"))))
        elif self.isChecked():                          # gesperrt, aber gewählt: gedämpftes Orange
            paint_metal(p, r)
            p.fillRect(r, alpha(Col.ORANGE_DEEP, 120))
        else:
            paint_metal(p, r)
            if self._variant == "danger" and h > 0:
                p.fillRect(r, alpha(Col.ERROR, round(150 * h)))

        # Akzentleiste links (wächst beim Überfahren)
        if not lit:
            accent = Col.ERROR if self._variant == "danger" else Col.ORANGE
            w = 3 + 3 * h
            p.fillRect(QRectF(r.left(), r.top(), w, r.height()), alpha(accent, 150 + round(105 * h)) if on
                       else alpha(Col.EDGE, 160))

        self._paint_sheen(p, r)

        # Innenglut + Rahmen
        glow = Col.ERROR if self._variant == "danger" else Col.ORANGE
        if on and (h > 0 or (lit and self._variant == "primary")):
            g = max(h, 0.35 + 0.65 * self._pulse) if self._variant == "primary" else h
            for i, a in enumerate((90, 50, 24)):
                p.setPen(QPen(alpha(glow if not lit else Col.ORANGE_HOT, round(a * g)), 1))
                p.drawRect(r.adjusted(i + 1, i + 1, -i - 1, -i - 1))
        border = mix(Col.EDGE, glow, h) if not lit else mix(Col.ORANGE_DEEP, Col.ORANGE_HOT, h)
        p.setPen(QPen(border if on else alpha(Col.EDGE, 120), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(r)

        if self._rivets:
            for x in (r.left() + 6, r.right() - 6):
                for y in (r.top() + 6, r.bottom() - 6):
                    paint_rivet(p, QPointF(x, y), 1.8)

        # Inhalt: Symbol + Beschriftung
        off = 1.0 if self.isDown() or self._press > 0.5 else 0.0
        if lit and on:
            fg = Col.TEXT_DARK
            ic = Col.TEXT_DARK
        elif on:
            fg = mix(Col.TEXT, QColor("#ffffff"), h)
            ic = mix(Col.STEEL, Col.ORANGE if self._variant != "danger" else QColor("#ffffff"), max(h, 0.55))
        else:
            fg = ic = alpha(Col.TEXT_DIM, 110)
        fm = QFontMetrics(self._font)
        tw = fm.horizontalAdvance(self.text())
        gap = 9 if self.text() else 0
        total = self._icon_size + gap + tw
        x0 = r.left() + 18 if self._align_left else r.center().x() - total / 2
        cy = r.center().y() + off
        icons.paint_icon(p, self._icon, QRectF(x0, cy - self._icon_size / 2, self._icon_size, self._icon_size), ic)
        p.setFont(self._font)
        text_rect = QRectF(x0 + self._icon_size + gap, r.top() + off, tw + 4, r.height())
        if lit and on:
            p.setPen(QColor(255, 255, 255, 70))
            p.drawText(text_rect.translated(0, 1), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())
        else:
            p.setPen(QColor(0, 0, 0, 190))
            p.drawText(text_rect.translated(0, 1), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())
        p.setPen(fg)
        p.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())

        if self._press > 0:
            p.fillRect(r, QColor(255, 170, 90, round(70 * self._press)))
        if self._kbd_focus() and on:
            p.setPen(QPen(alpha(Col.ORANGE_HOT, 160), 1, Qt.PenStyle.DotLine))
            p.drawRect(r.adjusted(3, 3, -3, -3))
        p.end()


class MenuTile(QAbstractButton, _Animated):
    """Start-Kachel: 100x100-px-Button mit Beschriftung darunter (gesamt klickbar)."""

    SQUARE = 100

    def __init__(self, caption: str, icon: str, hint: str, parent: QWidget | None = None, *, badge: str = "", new: bool = False):
        super().__init__(parent)
        self.setText(caption)
        self._badge = badge
        self._new = new
        self.setAccessibleName(caption + (" " + badge if badge else ""))
        self._icon = icon
        self.setToolTip(hint)
        self._font = font(14, QFont.Weight.Bold, 1.6)
        self.setFixedSize(210, self.SQUARE + 50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._init_anim()

    def square_rect(self) -> QRectF:
        s = self.SQUARE
        return QRectF((self.width() - s) / 2, 0, s, s)

    def enterEvent(self, e):
        self._anim_enter()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._anim_leave()
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._anim_press()
        super().mousePressEvent(e)

    def focusInEvent(self, e):
        self._focus_in(e)
        super().focusInEvent(e)

    def focusOutEvent(self, e):
        self._focus_out()
        super().focusOutEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover
        sq = self.square_rect().adjusted(0.5, 0.5, -0.5, -0.5)
        off = 1.0 if self.isDown() else 0.0
        sq_draw = sq.translated(0, off)

        if h > 0:                                        # Glutschein hinter der Kachel
            for i, a in enumerate((60, 34, 16, 6)):
                p.setPen(QPen(alpha(Col.ORANGE, round(a * h)), 1))
                p.drawRect(sq_draw.adjusted(-i - 1, -i - 1, i + 1, i + 1))
        paint_metal(p, sq_draw)
        if h > 0:
            p.fillRect(sq_draw, alpha(Col.ORANGE, round(40 * h)))
        self._paint_sheen(p, sq_draw)
        p.setPen(QPen(mix(Col.EDGE, Col.ORANGE, h), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(sq_draw)
        p.fillRect(QRectF(sq_draw.left(), sq_draw.bottom() - 3 - 2 * h, sq_draw.width(), 3 + 2 * h),
                   alpha(Col.ORANGE, 170 + round(85 * h)))
        for x in (sq_draw.left() + 5, sq_draw.right() - 5):
            for y in (sq_draw.top() + 5,):
                paint_rivet(p, QPointF(x, y), 1.6)
        isz = 46
        icons.paint_icon(p, self._icon, QRectF(sq_draw.center().x() - isz / 2, sq_draw.center().y() - isz / 2 - 2,
                                               isz, isz), mix(Col.STEEL, Col.ORANGE_HOT, max(h, 0.6)))
        if self._press > 0:
            p.fillRect(sq_draw, QColor(255, 170, 90, round(80 * self._press)))

        cap = QRectF(0, self.SQUARE + 8, self.width(), self.height() - self.SQUARE - 8)
        paint_engraved_text(p, cap, self.text(), self._font, mix(Col.TEXT, Col.ORANGE_HOT, h),
                            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap)
        if self._new:
            new_rect = QRectF(sq.right()-39, sq.top()+2, 39, 19)
            p.fillRect(new_rect, QColor("#3d2517"))
            p.setPen(QPen(Col.ORANGE, 1))
            p.drawRect(new_rect)
            paint_engraved_text(p, new_rect, tr("NEU"), font(10, QFont.Weight.Bold, 0), Col.ORANGE_HOT)
        if self._badge:
            badge = QRectF(sq.left()-10, sq.bottom()-22, sq.width()+20, 20)
            p.fillRect(badge, QColor("#3d2517"))
            p.setPen(QPen(Col.ORANGE, 1))
            p.drawRect(badge)
            paint_engraved_text(p, badge, self._badge, font(11, QFont.Weight.Bold, 0), Col.ORANGE_HOT)
        if self._kbd_focus():
            p.setPen(QPen(alpha(Col.ORANGE_HOT, 160), 1, Qt.PenStyle.DotLine))
            p.drawRect(sq.adjusted(-4, -4, 4, 4))
        p.end()


class MetalProgressBar(QWidget):
    """Fortschrittsbalken: eingelassene Rinne, glühende Orange-Füllung mit laufenden Riefen."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(26)
        self._value = 0.0
        self._text = ""
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def _tick(self):
        self._phase = (self._phase + 1.4) % 28
        self.update()

    def set_running(self, running: bool) -> None:
        if running:
            self._timer.start()
        else:
            self._timer.stop()
            self.update()

    def set_value(self, fraction: float, text: str | None = None) -> None:
        self._value = max(0.0, min(1.0, fraction))
        if text is not None:
            self._text = text
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        g = QLinearGradient(r.topLeft(), r.bottomLeft())
        g.setColorAt(0, QColor("#030303"))
        g.setColorAt(1, QColor("#17171a"))
        p.fillRect(r, g)
        p.setPen(QPen(QColor("#2f2f35"), 1))
        p.drawRect(r)
        if self._value > 0:
            fr = QRectF(r.left() + 2, r.top() + 2, (r.width() - 4) * self._value, r.height() - 4)
            p.fillRect(fr, orange_gradient(fr))
            p.save()
            p.setClipRect(fr)
            path = QPainterPath()
            x = fr.left() - 28 + self._phase
            while x < fr.right() + 28:
                path.moveTo(x, fr.bottom())
                path.lineTo(x + 10, fr.top())
                path.lineTo(x + 18, fr.top())
                path.lineTo(x + 8, fr.bottom())
                path.closeSubpath()
                x += 28
            p.fillPath(path, QColor(255, 255, 255, 34))
            p.fillRect(QRectF(fr.left(), fr.top(), fr.width(), fr.height() * 0.42), QColor(255, 255, 255, 40))
            p.restore()
            p.setPen(QPen(Col.ORANGE_HOT, 1))
            p.drawLine(QPointF(fr.right(), fr.top()), QPointF(fr.right(), fr.bottom()))
        if self._text:
            f = font(13, QFont.Weight.Bold, 1.2)
            paint_engraved_text(p, r, self._text, f, Col.TEXT)
        p.end()


class ElidedLabel(QWidget):
    """Einzeilige Beschriftung, die lange Pfade in der Mitte kürzt (voller Text als Tooltip)."""

    def __init__(self, text: str = "", px: int = 12, color: QColor = Col.TEXT_DIM, parent: QWidget | None = None):
        super().__init__(parent)
        self._text = text
        self._color = color
        self._font = font(px, QFont.Weight.Medium, 0.6)
        self.setFixedHeight(QFontMetrics(self._font).height() + 4)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)

    def setText(self, text: str) -> None:
        self._text = text
        self.setToolTip(text)
        self.update()

    def text(self) -> str:
        return self._text

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setFont(self._font)
        p.setPen(self._color)
        fm = QFontMetrics(self._font)
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   fm.elidedText(self._text, Qt.TextElideMode.ElideMiddle, self.width()))
        p.end()


class Plate(QFrame):
    """Genietete Metallplatte als Hintergrund für Bereiche."""

    def __init__(self, parent: QWidget | None = None, *, rivets: bool = True, accent: bool = True):
        super().__init__(parent)
        self._rivets = rivets
        self._accent = accent

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        paint_metal(p, r, QColor("#2a2a2f"), QColor("#1c1c20"), QColor("#121215"), 0.9)
        p.setPen(QPen(QColor("#3a3a41"), 1))
        p.drawRect(r)
        if self._accent:
            p.fillRect(QRectF(r.left(), r.bottom() - 2, r.width(), 2), alpha(Col.ORANGE, 210))
        if self._rivets:
            paint_rivets(p, r, 8, 2.6)
        p.end()


class SectionLabel(QWidget):
    """Gravierte Abschnittsbeschriftung mit Orange-Markierung."""

    def __init__(self, text: str, parent: QWidget | None = None):
        super().__init__(parent)
        self._text = text
        self._font = font(12, QFont.Weight.Bold, 2.2)
        self.setFixedHeight(22)
        fm = QFontMetrics(self._font)
        self.setMinimumWidth(fm.horizontalAdvance(text) + 22)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(QRectF(0, 5, 4, 12), Col.ORANGE)
        paint_engraved_text(p, QRectF(12, 0, self.width() - 12, self.height()), self._text, self._font,
                            Col.TEXT_DIM, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        p.end()


# --- Thumbnail-Kacheln -----------------------------------------------------------

ROLE_PATH = Qt.ItemDataRole.UserRole + 1
ROLE_PIXMAP = Qt.ItemDataRole.UserRole + 2
ROLE_INFO = Qt.ItemDataRole.UserRole + 3
ROLE_STATE = Qt.ItemDataRole.UserRole + 4      # "loading" | "ok" | "error"
ROLE_ON = Qt.ItemDataRole.UserRole + 5         # für die Bearbeitung ausgewählt


class ThumbDelegate(QStyledItemDelegate):
    TILE = QSize(158, 192)
    IMG = 132

    def sizeHint(self, _option, _index) -> QSize:
        return self.TILE

    def paint(self, p: QPainter, option, index) -> None:
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        r = QRectF(option.rect).adjusted(5.5, 5.5, -5.5, -5.5)
        on = bool(index.data(ROLE_ON))
        state = index.data(ROLE_STATE)
        hover = bool(option.state & QStyle.StateFlag.State_MouseOver)

        paint_metal(p, r, QColor("#222226"), QColor("#18181b"), QColor("#101012"), 0.7)
        img = QRectF(r.left() + 6, r.top() + 6, r.width() - 12, self.IMG)
        p.fillRect(img, QColor("#050506"))

        pm = index.data(ROLE_PIXMAP)
        if state == "ok" and pm is not None and not pm.isNull():
            dpr = pm.devicePixelRatio() or 1.0
            pw, ph = pm.width() / dpr, pm.height() / dpr
            scale = min(1.0, img.width() / pw, img.height() / ph)
            tw, th = pw * scale, ph * scale
            target = QRectF(img.center().x() - tw / 2, img.center().y() - th / 2, tw, th)
            p.drawPixmap(target, pm, QRectF(pm.rect()))
        elif state == "error":
            p.fillRect(img, alpha(Col.ERROR, 40))
            icons.paint_icon(p, "warn", QRectF(img.center().x() - 16, img.center().y() - 22, 32, 32), Col.ERROR)
            p.setPen(Col.ERROR)
            p.setFont(font(12, QFont.Weight.Bold, 1.5))
            p.drawText(img.adjusted(0, 40, 0, 0), Qt.AlignmentFlag.AlignCenter, tr('FEHLER'))
        else:
            p.setPen(Col.TEXT_DIM)
            p.setFont(font(11, QFont.Weight.Bold, 2.0))
            p.drawText(img, Qt.AlignmentFlag.AlignCenter, tr('LÄDT …'))

        if state == "ok" and not on:                   # abgewählt: abgedunkelt + Schraffur
            p.fillRect(img, QColor(0, 0, 0, 175))
            p.save()
            p.setClipRect(img)
            p.setPen(QPen(QColor(255, 255, 255, 18), 6))
            x = img.left() - img.height()
            while x < img.right():
                p.drawLine(QPointF(x, img.bottom()), QPointF(x + img.height(), img.top()))
                x += 16
            p.restore()
            p.setPen(Col.TEXT_DIM)
            p.setFont(font(11, QFont.Weight.Bold, 2.0))
            p.drawText(img, Qt.AlignmentFlag.AlignCenter, tr('ABGEWÄHLT'))

        # Auswahlmarke oben rechts
        b = QRectF(img.right() - 22, img.top() + 4, 18, 18)
        if state == "ok":
            if on:
                p.fillRect(b, orange_gradient(b))
                icons.paint_icon(p, "ok", b.adjusted(2, 2, -2, -2), Col.TEXT_DARK)
            else:
                p.fillRect(b, QColor("#1b1b1e"))
                p.setPen(QPen(Col.EDGE, 1))
                p.drawRect(b)

        # Beschriftung
        info = index.data(ROLE_INFO) or {}
        name = index.data(Qt.ItemDataRole.DisplayRole) or ""
        f1 = font(12, QFont.Weight.DemiBold, 0.4)
        f2 = font(11, QFont.Weight.Medium, 0.3)
        fm = QFontMetrics(f1)
        tr = QRectF(r.left() + 8, img.bottom() + 5, r.width() - 16, 18)
        p.setFont(f1)
        p.setPen(Col.TEXT if on or state != "ok" else Col.TEXT_DIM)
        p.drawText(tr, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   fm.elidedText(name, Qt.TextElideMode.ElideMiddle, int(tr.width())))
        p.setFont(f2)
        p.setPen(Col.TEXT_DIM)
        p.drawText(tr.translated(0, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   info.get("label", ""))

        # Rahmen
        if state == "ok" and on:
            p.setPen(QPen(mix(Col.ORANGE, Col.ORANGE_HOT, 1.0 if hover else 0.0), 2))
            p.drawRect(r.adjusted(0.5, 0.5, -0.5, -0.5))
        else:
            p.setPen(QPen(mix(QColor("#36363c"), Col.STEEL, 0.5 if hover else 0.0), 1))
            p.drawRect(r)
        p.restore()
