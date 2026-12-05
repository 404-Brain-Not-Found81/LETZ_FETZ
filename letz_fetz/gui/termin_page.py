"""Integrierter Terminkalender im LETZ_FETZ-Metalldesign.

Fachlogik und Dateiformat stammen unverändert aus TerminTool/termin_tool.py.
Die Oberfläche nutzt denselben Qt-Eventloop wie die Bildwerkstatt (kein zweites Tk-Fenster).
"""
from __future__ import annotations
from .language import tr, language

import calendar
from datetime import date, datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QGridLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QPlainTextEdit, QScrollArea, QSpinBox, QSplitter,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from TerminTool import termin_tool as T
from .dialogs import MessageDialog
from .frameless import MetalDialog
from .theme import Col, font
from .widgets import MetalButton, Plate, SectionLabel


TERMIN_INPUT_STYLE = """
QComboBox, QSpinBox {
    background: #0c0c0e; color: #ece7dd; border: 1px solid #3a3a40;
    padding: 4px 6px; selection-background-color: #ff7a1a;
    selection-color: #140a03;
}
QComboBox:focus, QSpinBox:focus { border: 1px solid #ff7a1a; }
QComboBox::drop-down { border-left: 1px solid #3a3a40; width: 24px; background: #2c2c31; }
QComboBox QAbstractItemView {
    background: #141416; color: #ece7dd; border: 1px solid #ff7a1a;
    selection-background-color: #ff7a1a; selection-color: #140a03;
}
QSpinBox::up-button, QSpinBox::down-button {
    background: #34343a; border: 1px solid #171719; width: 20px;
}
QSpinBox::up-arrow, QSpinBox::down-arrow { width: 7px; height: 7px; }
QTableWidget { color: #ece7dd; background: #0c0c0e;
    alternate-background-color: #121215; border: 1px solid #2a2a2f; }
QTableWidget::item:selected { background: #723511; color: #ffffff; }
"""


REMINDER_PRESETS = (
    "", "5 Minuten vorher", "10 Minuten vorher", "15 Minuten vorher",
    "30 Minuten vorher", "1 Stunde vorher", "2 Stunden vorher",
    "1 Tag vorher", "2 Tage vorher", "1 Woche vorher",
)


def _text(value: str, px: int = 12, bold: bool = False) -> QLabel:
    widget = QLabel(value)
    widget.setFont(font(px, QFont.Weight.Bold if bold else QFont.Weight.Medium, 0.3))
    widget.setStyleSheet(f"color: {Col.TEXT.name()}; background: transparent")
    return widget


def _button(text: str, icon: str = "ok", primary: bool = False, size: int = 34) -> MetalButton:
    return MetalButton(text, icon, variant="primary" if primary else "metal",
                       height=size, font_px=11)


class _Picker(MetalDialog):
    """Metallrahmen für Kalender-, Uhrzeit- und Erinnerungsdialoge."""

    def __init__(self, parent: QWidget, title: str, width: int, height: int):
        super().__init__(parent, title)
        self.setStyleSheet(TERMIN_INPUT_STYLE)
        self.resize(width, height)
        self.layout_body = QVBoxLayout(self.body)
        self.layout_body.setContentsMargins(16, 16, 16, 16)
        self.layout_body.setSpacing(10)
        self.value: str | None = None

    def _actions(self, *, clear: bool = False) -> None:
        row = QHBoxLayout()
        row.addStretch(1)
        if clear:
            btn_clear = _button(tr('LEEREN'), "cancel")
            btn_clear.clicked.connect(self._clear)
            row.addWidget(btn_clear)
        btn_cancel = _button(tr('ABBRECHEN'), "back")
        btn_accept = _button(tr('ÜBERNEHMEN'), "ok", True)
        btn_cancel.clicked.connect(self.reject)
        btn_accept.clicked.connect(self._accept)
        row.addWidget(btn_cancel)
        row.addWidget(btn_accept)
        self.layout_body.addLayout(row)

    def _clear(self) -> None:
        self.value = ""
        self.accept()

    def _accept(self) -> None:
        raise NotImplementedError

    def _error(self, message: str) -> None:
        MessageDialog(self, tr('EINGABE PRÜFEN'), message).exec()


class CalendarPicker(_Picker):
    """Kalender mit ausschließlich LETZ_FETZ-MetalButtons."""

    def __init__(self, parent: QWidget, initial: str):
        super().__init__(parent, tr('DATUM AUSWÄHLEN'), 540, 510)
        try:
            selected = datetime.strptime(T.normalize_date(initial), T.DATE_FORMAT).date()
        except ValueError:
            selected = date.today()
        self.year, self.month, self.day = selected.year, selected.month, selected.day

        nav = QHBoxLayout()
        prev = _button("◀", "back")
        following = _button("▶", "convert")
        self.month_label = _text("", 17, True)
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prev.clicked.connect(lambda: self._change(-1))
        following.clicked.connect(lambda: self._change(1))
        nav.addWidget(prev)
        nav.addWidget(self.month_label, 1)
        nav.addWidget(following)
        self.layout_body.addLayout(nav)

        self.calendar_grid = QGridLayout()
        self.calendar_grid.setSpacing(3)
        for column, title in enumerate((tr('MO'), tr('DI'), tr('MI'), tr('DO'), tr('FR'), tr('SA'), tr('SO'))):
            label = _text(title, 11, True)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.calendar_grid.addWidget(label, 0, column)
        self.day_buttons: list[MetalButton] = []
        for pos in range(42):
            button = _button("", "ok", size=33)
            button.setMinimumWidth(46)
            button.clicked.connect(lambda _=False, index=pos: self._choose(index))
            self.calendar_grid.addWidget(button, pos // 7 + 1, pos % 7)
            self.day_buttons.append(button)
        self.layout_body.addLayout(self.calendar_grid)
        today = _button(tr('HEUTE'), "ok")
        today.clicked.connect(self._today)
        self.layout_body.addWidget(today)
        self._actions()
        self._render_month()

    def _change(self, delta: int) -> None:
        month = self.month + delta
        year = self.year
        if month < 1:
            month, year = 12, year - 1
        elif month > 12:
            month, year = 1, year + 1
        if 1 <= year <= 9999:
            self.month, self.year = month, year
            self._render_month()

    def _render_month(self) -> None:
        self.month_label.setText(f"{T.GERMAN_MONTHS[self.month] if language() == 'de' else calendar.month_name[self.month]} {self.year}")
        weeks = calendar.Calendar(firstweekday=calendar.MONDAY).monthdayscalendar(self.year, self.month)
        days = [day for week in weeks for day in week]
        for idx, button in enumerate(self.day_buttons):
            day_value = days[idx] if idx < len(days) else 0
            button.setVisible(day_value > 0)
            if day_value:
                button.setText(f"{day_value:02d}")
                button.setToolTip(f"{day_value:02d}.{self.month:02d}.{self.year:04d}")
                button.setProperty("date_day", day_value)
                button.setChecked(False)

    def _choose(self, idx: int) -> None:
        day_value = self.day_buttons[idx].property("date_day")
        if day_value:
            self.day = int(day_value)
            self.value = date(self.year, self.month, self.day).strftime(T.DATE_FORMAT)
            self.accept()

    def _today(self) -> None:
        self.value = date.today().strftime(T.DATE_FORMAT)
        self.accept()

    def _accept(self) -> None:
        last_day = calendar.monthrange(self.year, self.month)[1]
        self.value = date(self.year, self.month, min(self.day, last_day)).strftime(T.DATE_FORMAT)
        self.accept()


class TimePicker(_Picker):
    def __init__(self, parent: QWidget, initial: str):
        super().__init__(parent, tr('UHRZEIT AUSWÄHLEN'), 450, 230)
        try:
            parts = T.normalize_time(initial).split(":")
            hour, minute = int(parts[0]), int(parts[1])
        except ValueError:
            now = datetime.now()
            hour, minute = now.hour, now.minute
        row = QHBoxLayout()
        for title, maximum, initial_value, name in (
            (tr('STUNDE'), 23, hour, "hour"), ("MINUTE", 59, minute, "minute")
        ):
            col = QVBoxLayout()
            col.addWidget(_text(title, 12, True))
            spin = QSpinBox()
            spin.setRange(0, maximum)
            spin.setValue(initial_value)
            spin.setDisplayIntegerBase(10)
            spin.setFixedHeight(38)
            setattr(self, name, spin)
            col.addWidget(spin)
            row.addLayout(col)
        self.layout_body.addLayout(row)
        self.layout_body.addStretch(1)
        self._actions()

    def _accept(self) -> None:
        self.value = T.normalize_time(f"{self.hour.value():02d}:{self.minute.value():02d}")
        self.accept()


class ReminderPicker(_Picker):
    UNITS = ("Minuten", "Stunden", "Tage", "Wochen")

    def __init__(self, parent: QWidget, initial: str):
        super().__init__(parent, tr('ERINNERUNG AUSWÄHLEN'), 480, 260)
        amount, unit = T.ReminderDialog._parse_initial(initial)
        self.layout_body.addWidget(_text(tr('ZEITSPANNE VOR DEM TERMIN'), 12, True))
        row = QHBoxLayout()
        self.amount = QSpinBox()
        self.amount.setRange(1, 999)
        self.amount.setValue(int(amount))
        self.unit = QComboBox()
        self.unit.addItems(self.UNITS if language() == "de" else ("minutes", "hours", "days", "weeks"))
        self.unit.setCurrentIndex(self.UNITS.index(unit) if unit in self.UNITS else 0)
        self.amount.setFixedHeight(38)
        self.unit.setFixedHeight(38)
        row.addWidget(self.amount)
        row.addWidget(self.unit, 1)
        self.layout_body.addLayout(row)
        self.layout_body.addStretch(1)
        self._actions(clear=True)

    def _accept(self) -> None:
        amount, unit = self.amount.value(), self.UNITS[self.unit.currentIndex()]
        if amount == 1:
            unit = {"Minuten": "Minute", "Stunden": "Stunde",
                    "Tage": "Tag", "Wochen": "Woche"}[unit]
        self.value = f"{amount} {unit} vorher"
        self.accept()


class TerminPage(QWidget):
    """Vollständige Terminverwaltung als vierter LETZ_FETZ-Bereich."""

    back = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setStyleSheet(TERMIN_INPUT_STYLE)
        self.appointments: list[T.Appointment] = []
        self.selected_index: int | None = None
        self._form_loading = False
        self._build_ui()
        self._load_existing()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 12)
        root.setSpacing(10)

        header = Plate()
        hl = QHBoxLayout(header)
        hl.setContentsMargins(18, 10, 18, 10)
        back = _button(tr('MENÜ'), "back", size=38)
        back.clicked.connect(self.back.emit)
        title = _text(tr('TERMIN-TOOL'), 22, True)
        title.setStyleSheet(f"color: {Col.ORANGE.name()}; background: transparent")
        hl.addWidget(back)
        hl.addSpacing(16)
        hl.addWidget(title)
        hl.addStretch(1)
        hl.addWidget(_text(tr('100 TERMINE · 5 ERINNERUNGEN / TERMIN'), 11))
        root.addWidget(header)
        info = _text(tr("Dieses Tool ist ein Prompt für ChatGPT/Gemini um einen Termin in den Kalender einzutragen."), 13)
        info.setWordWrap(True)
        root.addWidget(info)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        root.addWidget(splitter, 1)

        form_scroll = QScrollArea()
        form_scroll.setWidgetResizable(True)
        form_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        form_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        form = Plate(rivets=False, accent=False)
        fl = QVBoxLayout(form)
        fl.setContentsMargins(16, 13, 16, 13)
        fl.setSpacing(10)
        fl.addWidget(SectionLabel(tr('TERMIN ANLEGEN / BEARBEITEN')))
        grid = QGridLayout()
        grid.setHorizontalSpacing(7)
        grid.setVerticalSpacing(7)
        grid.setColumnStretch(1, 1)

        self.emoji = QLineEdit()
        self.emoji.setPlaceholderText((tr('Optional, Standard: ') + f'{T.DEFAULT_EMOJI}'))
        self.title = QLineEdit()
        self.title.setPlaceholderText(tr('Termintitel'))
        self.date = QLineEdit(date.today().strftime(T.DATE_FORMAT))
        self.time = QLineEdit(datetime.now().strftime(T.TIME_FORMAT))
        self.duration = QComboBox()
        self.duration.setEditable(True)
        self.duration.addItems(T.DURATION_PRESETS)
        self.duration.setCurrentText(str(T.DEFAULT_DURATION_MINUTES))
        for widget in (self.emoji, self.title, self.date, self.time, self.duration):
            widget.setFixedHeight(36)

        rows = (
            ("EMOJI", self.emoji, None),
            (tr('TERMINTITEL *'), self.title, None),
            (tr('DATUM *'), self.date, (tr('KALENDER'), "calendar", self._open_calendar)),
            (tr('UHRZEIT *'), self.time, (tr('UHRZEIT'), "clock", self._open_time)),
            (tr('DAUER (MIN.) *'), self.duration, None),
        )
        for idx, (label, control, option) in enumerate(rows):
            grid.addWidget(_text(label, 11, True), idx, 0)
            grid.addWidget(control, idx, 1)
            if option:
                caption, icon, handler = option
                btn = _button(caption, icon)
                btn.clicked.connect(handler)
                grid.addWidget(btn, idx, 2)
        fl.addLayout(grid)
        fl.addWidget(SectionLabel(tr('ERINNERUNGEN · MAXIMAL 5')))
        info = _text(tr('OHNE ERINNERUNG: AUTOMATISCH 30 MINUTEN VORHER'), 10)
        info.setWordWrap(True)
        fl.addWidget(info)
        reminder_grid = QGridLayout()
        reminder_grid.setHorizontalSpacing(7)
        reminder_grid.setVerticalSpacing(5)
        reminder_grid.setColumnStretch(1, 1)
        self.reminders: list[QComboBox] = []
        for index in range(T.MAX_REMINDERS):
            reminder_grid.addWidget(_text((tr('ERINNERUNG ') + f'{index + 1}'), 10, True), index, 0)
            combo = QComboBox()
            combo.setEditable(True)
            combo.addItems(REMINDER_PRESETS)
            combo.setFixedHeight(34)
            self.reminders.append(combo)
            reminder_grid.addWidget(combo, index, 1)
            picker = _button(tr('AUSWÄHLEN'), "clock")
            picker.clicked.connect(lambda _=False, i=index: self._open_reminder(i))
            reminder_grid.addWidget(picker, index, 2)
        fl.addLayout(reminder_grid)
        fl.addWidget(SectionLabel(tr('TERMINBESCHREIBUNG')))
        self.description = QPlainTextEdit()
        self.description.setPlaceholderText(tr('Beschreibung eingeben …'))
        self.description.setMinimumHeight(115)
        fl.addWidget(self.description)
        actions = QHBoxLayout()
        actions.setSpacing(5)
        self.btn_add = _button(tr('HINZUFÜGEN'), "ok", True, 39)
        self.btn_update = _button(tr('AKTUALISIEREN'), "convert", size=39)
        self.btn_clear = _button(tr('LEEREN'), "cancel", size=39)
        self.btn_add.clicked.connect(self._add)
        self.btn_update.clicked.connect(self._update)
        self.btn_clear.clicked.connect(self._clear)
        for btn in (self.btn_add, self.btn_update, self.btn_clear):
            actions.addWidget(btn)
        fl.addLayout(actions)
        fl.addStretch(1)
        form_scroll.setWidget(form)
        splitter.addWidget(form_scroll)

        table_plate = Plate(rivets=False, accent=False)
        tl = QVBoxLayout(table_plate)
        tl.setContentsMargins(16, 13, 16, 13)
        tl.setSpacing(10)
        count_row = QHBoxLayout()
        count_row.addWidget(SectionLabel(tr('TERMINÜBERSICHT')))
        self.count = _text(tr('0 / 100 TERMINE'), 12, True)
        count_row.addStretch(1)
        count_row.addWidget(self.count)
        tl.addLayout(count_row)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels((tr('DATUM'), tr('ZEIT'), tr('DAUER'), tr('TITEL'), tr('ERINNERUNGEN')))
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnWidth(0, 98)
        self.table.setColumnWidth(1, 65)
        self.table.setColumnWidth(2, 90)
        self.table.setColumnWidth(4, 104)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self._select)
        tl.addWidget(self.table, 1)
        list_actions = QHBoxLayout()
        list_actions.setSpacing(7)
        self.btn_delete = _button(tr('AUSWAHL LÖSCHEN'), "cancel", size=40)
        self.btn_delete_all = _button(tr('ALLE LÖSCHEN'), "cancel", size=40)
        self.btn_save = _button(tr('SPEICHERN'), "ok", True, 40)
        self.btn_delete.clicked.connect(self._delete)
        self.btn_delete_all.clicked.connect(self._delete_all)
        self.btn_save.clicked.connect(self._save)
        list_actions.addWidget(self.btn_delete)
        list_actions.addWidget(self.btn_delete_all)
        list_actions.addStretch(1)
        list_actions.addWidget(self.btn_save)
        tl.addLayout(list_actions)
        splitter.addWidget(table_plate)
        splitter.setStretchFactor(0, 45)
        splitter.setStretchFactor(1, 55)
        splitter.setSizes([550, 700])
        splitter.widget(0).setMinimumWidth(405)
        splitter.widget(1).setMinimumWidth(380)

        footer = Plate(rivets=False, accent=False)
        foot = QVBoxLayout(footer)
        foot.setContentsMargins(14, 8, 14, 8)
        self.status = _text(tr('BEREIT'), 12)
        foot.addWidget(self.status)
        path = _text((tr('DATEI: ') + f'{T.output_path()}'), 10)
        path.setWordWrap(True)
        foot.addWidget(path)
        root.addWidget(footer)

    def _open_calendar(self) -> None:
        picker = CalendarPicker(self, self.date.text())
        if picker.exec() and picker.value is not None:
            self.date.setText(picker.value)

    def _open_time(self) -> None:
        picker = TimePicker(self, self.time.text())
        if picker.exec() and picker.value is not None:
            self.time.setText(picker.value)

    def _open_reminder(self, index: int) -> None:
        picker = ReminderPicker(self, self.reminders[index].currentText())
        if picker.exec() and picker.value is not None:
            self.reminders[index].setCurrentText(picker.value)

    def _form_appointment(self) -> T.Appointment:
        return T.validate_appointment(T.Appointment(
            emoji=self.emoji.text(), title=self.title.text(),
            date_text=self.date.text(), time_text=self.time.text(),
            duration_minutes=self.duration.currentText(),
            reminders=[combo.currentText() for combo in self.reminders],
            description=self.description.toPlainText(),
        ))

    @staticmethod
    def _values(appointment: T.Appointment) -> tuple[str, ...]:
        reminders = str(len(appointment.reminders)) if appointment.reminders else "1 (auto)"
        return (appointment.date_text, appointment.time_text,
                f"{appointment.duration_minutes} Min.", appointment.full_title, reminders)

    def _set_row(self, index: int, appointment: T.Appointment) -> None:
        # Nur die betroffene Tabellenzeile verändern; andere Termine bleiben unverändert.
        for col, value in enumerate(self._values(appointment)):
            existing = self.table.item(index, col)
            if existing is None:
                existing = QTableWidgetItem()
                existing.setFlags(existing.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(index, col, existing)
            existing.setText(value)
            if col in (0, 1, 2, 4):
                existing.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

    def _update_count(self) -> None:
        self.count.setText((f'{len(self.appointments)}' + ' / ' + f'{T.MAX_APPOINTMENTS}' + tr(' TERMINE')))

    def _error(self, message: str) -> None:
        MessageDialog(self, tr('EINGABE PRÜFEN'), message).exec()

    def _info(self, title: str, message: str) -> None:
        MessageDialog(self, title, message).exec()

    def _confirm(self, title: str, message: str) -> bool:
        dialog = MessageDialog(self, title, message,
                               [(tr('ABBRECHEN'), "back", False), (tr('BESTÄTIGEN'), "ok", True)])
        dialog.exec()
        return dialog.choice == 1

    def _add(self) -> None:
        if len(self.appointments) >= T.MAX_APPOINTMENTS:
            self._error((tr('Es können maximal ') + f'{T.MAX_APPOINTMENTS}' + tr(' Termine angelegt werden.')))
            return
        try:
            appointment = self._form_appointment()
        except ValueError as exc:
            self._error(str(exc))
            return
        row = len(self.appointments)
        self.appointments.append(appointment)
        self.table.insertRow(row)
        self._set_row(row, appointment)
        self._update_count()
        self._clear(keep_date_time=True)
        self.status.setText((tr('TERMIN HINZUGEFÜGT · ') + f'{len(self.appointments)}' + tr(' TERMINE')))

    def _update(self) -> None:
        index = self.selected_index
        if index is None or not 0 <= index < len(self.appointments):
            self._info(tr('KEINE AUSWAHL'), tr('Bitte zuerst einen Termin in der Tabelle auswählen.'))
            return
        try:
            appointment = self._form_appointment()
        except ValueError as exc:
            self._error(str(exc))
            return
        self.appointments[index] = appointment
        self._set_row(index, appointment)
        self.status.setText(tr('AUSGEWÄHLTER TERMIN AKTUALISIERT'))

    def _select(self) -> None:
        if self._form_loading:
            return
        index = self.table.currentRow()
        if index < 0 or not self.table.selectedItems():
            self.selected_index = None
            return
        if index >= len(self.appointments):
            return
        appointment = self.appointments[index]
        self.selected_index = index
        self.emoji.setText(appointment.emoji)
        self.title.setText(appointment.title)
        self.date.setText(appointment.date_text)
        self.time.setText(appointment.time_text)
        self.duration.setCurrentText(str(appointment.duration_minutes))
        for idx, combo in enumerate(self.reminders):
            combo.setCurrentText(appointment.reminders[idx] if idx < len(appointment.reminders) else "")
        self.description.setPlainText(appointment.description)
        self.status.setText((tr('TERMIN ') + f'{index + 1}' + tr(' AUSGEWÄHLT')))

    def _clear(self, keep_date_time: bool = False) -> None:
        # Qt clicked(bool) übergibt ggf. False; niemals False als keep_date_time behandeln.
        self._form_loading = True
        try:
            self.emoji.clear()
            self.title.clear()
            if not keep_date_time:
                self.date.setText(date.today().strftime(T.DATE_FORMAT))
                self.time.setText(datetime.now().strftime(T.TIME_FORMAT))
            self.duration.setCurrentText(str(T.DEFAULT_DURATION_MINUTES))
            for combo in self.reminders:
                combo.setCurrentText("")
            self.description.clear()
            self.selected_index = None
            self.table.clearSelection()
        finally:
            self._form_loading = False
        self.status.setText(tr('FELDER GELEERT'))

    def _delete(self) -> None:
        index = self.selected_index
        if index is None or not 0 <= index < len(self.appointments):
            self._info(tr('KEINE AUSWAHL'), tr('Bitte zuerst einen Termin auswählen.'))
            return
        if not self._confirm(tr('TERMIN LÖSCHEN'), ('„' + f'{self.appointments[index].full_title}' + tr('“ wirklich löschen?'))):
            return
        self._form_loading = True
        try:
            del self.appointments[index]
            self.table.removeRow(index)
        finally:
            self._form_loading = False
        self._update_count()
        self._clear(keep_date_time=True)
        self.status.setText(tr('TERMIN GELÖSCHT'))

    def _delete_all(self) -> None:
        if not self.appointments:
            return
        if not self._confirm(tr('ALLE TERMINE LÖSCHEN'), tr('Wirklich alle Termine aus der Liste löschen?')):
            return
        self.appointments.clear()
        self._form_loading = True
        try:
            self.table.setRowCount(0)
        finally:
            self._form_loading = False
        self._clear(keep_date_time=True)
        self._update_count()
        self.status.setText(tr('ALLE TERMINE GELÖSCHT · NOCH NICHT GESPEICHERT'))

    def _save(self) -> None:
        try:
            path = T.save_appointments(self.appointments)
        except (OSError, ValueError) as exc:
            self._error((tr('Termine.txt konnte nicht gespeichert werden:\n') + f'{exc}'))
            return
        self.status.setText((f'{len(self.appointments)}' + tr(' TERMINE GESPEICHERT · DESKTOP / ') + f'{path.name}'))
        self._info(tr('GESPEICHERT'), (f'{len(self.appointments)}' + tr(' Termine gespeichert in:\n') + f'{path}'))

    def _load_existing(self) -> None:
        try:
            loaded = T.load_appointments()
        except (OSError, UnicodeError) as exc:
            self.status.setText((tr('DATEI NICHT LESBAR: ') + f'{exc}'))
            return
        self.appointments = loaded
        self._form_loading = True
        try:
            self.table.setRowCount(len(loaded))
            for index, appointment in enumerate(loaded):
                self._set_row(index, appointment)
        finally:
            self._form_loading = False
        self._update_count()
        self.status.setText((f'{len(loaded)}' + tr(' VORHANDENE TERMINE GELADEN')) if loaded else tr('BEREIT'))
