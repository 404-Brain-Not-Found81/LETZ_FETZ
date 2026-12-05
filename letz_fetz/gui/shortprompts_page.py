"""LF_SHORTPROMPTS, native Werkzeugseite im LETZ_FETZ-Metalldesign."""
from __future__ import annotations
from .language import tr

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QGuiApplication, QFont
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
                               QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, QSplitter)

from LF_SHORTPROMPTS import directory
from LF_SHORTPROMPTS.server import RequestError
from .dialogs import MessageDialog
from .frameless import MetalDialog
from .theme import Col, font
from .widgets import MetalButton, Plate, SectionLabel

ROLE = Qt.ItemDataRole.UserRole
ERRORS = (OSError, ValueError, RequestError)


def label(text, color=Col.TEXT, size=13):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setFont(font(size, QFont.Weight.DemiBold, 0.3))
    widget.setStyleSheet(f"color: {color.name()}; background: transparent;")
    widget.setWordWrap(True)
    return widget


def button(text, icon, *, variant="metal"):
    return MetalButton(text, icon, height=36, font_px=12, variant=variant)


class AddDialog(MetalDialog):
    def __init__(self, parent, names, selected):
        super().__init__(parent, tr('KURZPROMPT HINZUFÜGEN'))
        self.resize(620, 480)
        self.setMinimumSize(500, 400)
        self.payload = None
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.addWidget(SectionLabel(tr('KATEGORIE')))
        self.category = QComboBox()
        self.category.setStyleSheet("QComboBox {background:#0c0c0e;color:#ece7dd;border:1px solid #3a3a40;padding:7px;} QComboBox QAbstractItemView {background:#151518;color:#ece7dd;}")
        for name in names:
            self.category.addItem(name, name)
        self.category.addItem(tr('+ Neue Kategorie hinzufügen'), None)
        if selected in names:
            self.category.setCurrentIndex(names.index(selected))
        layout.addWidget(self.category)
        self.new_category = QLineEdit()
        self.new_category.setMaxLength(200)
        self.new_category.setPlaceholderText(tr('Name der neuen Kategorie'))
        layout.addWidget(self.new_category)
        layout.addWidget(SectionLabel(tr('KURZPROMPT')))
        self.prompt = QLineEdit()
        self.prompt.setMaxLength(300)
        self.prompt.setPlaceholderText("/meinprompt")
        layout.addWidget(self.prompt)
        layout.addWidget(SectionLabel(tr('BESCHREIBUNG')))
        self.description = QPlainTextEdit()
        self.description.setPlaceholderText(tr('Was macht dieser Kurzprompt?'))
        layout.addWidget(self.description, 1)
        self.error = label("", Col.ORANGE)
        layout.addWidget(self.error)
        actions = QHBoxLayout()
        actions.addStretch(1)
        cancel = button(tr('ABBRECHEN'), "back")
        save = button(tr('SPEICHERN'), "ok", variant="primary")
        actions.addWidget(cancel)
        actions.addWidget(save)
        layout.addLayout(actions)
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.submit)
        self.category.currentIndexChanged.connect(self.sync_category)
        self.sync_category()

    def sync_category(self, *_):
        create = self.category.currentData() is None
        self.new_category.setVisible(create)
        self.new_category.setEnabled(create)

    def submit(self):
        create = self.category.currentData() is None
        self.payload = {"action": "add", "category": self.new_category.text().strip() if create else self.category.currentData(),
                        "newCategory": create, "prompt": self.prompt.text().strip(),
                        "description": self.description.toPlainText().strip()}
        try:
            directory.commit(self.payload)
        except ERRORS as exc:
            self.error.setText(str(exc))
            return
        self.accept()


class ShortpromptsPage(QWidget):
    back = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.loaded = False
        self._building = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        top = Plate()
        row = QHBoxLayout(top)
        row.setContentsMargins(16, 10, 16, 12)
        menu = button(tr('MENÜ'), "back")
        row.addWidget(menu)
        row.addWidget(label("SHORTPROMPTS", Col.ORANGE, 23), 1)
        self.total = label("", Col.STEEL)
        row.addWidget(self.total)
        layout.addWidget(top)

        toolbar = Plate()
        tools = QVBoxLayout(toolbar)
        tools.setContentsMargins(15, 9, 15, 12)
        search_row = QHBoxLayout()
        search_row.addWidget(SectionLabel(tr('SUCHE')))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(tr('Prompt, Beschreibung oder Kategorie suchen …'))
        search_row.addWidget(self.search_edit, 1)
        self.reset = button(tr('LEEREN'), "cancel")
        search_row.addWidget(self.reset)
        tools.addLayout(search_row)
        actions = QHBoxLayout()
        self.add = button(tr('PROMPT HINZUFÜGEN'), "add", variant="primary")
        self.expand = button(tr('ALLE ÖFFNEN'), "down")
        self.collapse = button(tr('ALLE SCHLIESSEN'), "up")
        for item in (self.add, self.expand, self.collapse):
            actions.addWidget(item)
        actions.addStretch(1)
        tools.addLayout(actions)
        layout.addWidget(toolbar)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        left = Plate(rivets=False)
        ls = QVBoxLayout(left)
        ls.setContentsMargins(12, 10, 12, 12)
        ls.addWidget(SectionLabel(tr('THEMENGEBIETE')))
        self.count = label("", Col.STEEL)
        ls.addWidget(self.count)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(1)
        self.tree.setHeaderHidden(True)
        self.tree.setUniformRowHeights(True)
        self.tree.setAnimated(False)
        self.tree.setIndentation(22)
        self.tree.setAlternatingRowColors(True)
        self.tree.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.tree.setStyleSheet("QTreeWidget::item {height:29px;} QTreeWidget::item:selected {background:#663819;color:#ffffff;}")
        ls.addWidget(self.tree, 1)
        self.delete_category = button(tr('KATEGORIE LÖSCHEN'), "close", variant="danger")
        ls.addWidget(self.delete_category)
        splitter.addWidget(left)

        right = Plate(rivets=False)
        rs = QVBoxLayout(right)
        rs.setContentsMargins(12, 10, 12, 12)
        rs.addWidget(SectionLabel(tr('KURZPROMPT / BESCHREIBUNG')))
        self.command = QLineEdit()
        self.command.setReadOnly(True)
        self.command.setPlaceholderText(tr('Kurzprompt auswählen'))
        rs.addWidget(self.command)
        self.description = QPlainTextEdit()
        self.description.setReadOnly(True)
        self.description.setPlaceholderText(tr('Vollständige Beschreibung des ausgewählten Kurzprompts'))
        rs.addWidget(self.description, 1)
        detail = QHBoxLayout()
        self.copy = button(tr('KOPIEREN'), "copy")
        self.delete_prompt = button(tr('LÖSCHEN'), "close", variant="danger")
        detail.addWidget(self.copy)
        detail.addWidget(self.delete_prompt)
        rs.addLayout(detail)
        rs.addWidget(SectionLabel(tr('PROMPTGENERATOR')))
        rs.addWidget(label(tr('Kurzprompts kombinieren und mit eigenen Anweisungen ergänzen.'), Col.TEXT_DIM, 12))
        self.generator = QPlainTextEdit()
        self.generator.setPlaceholderText(tr('Kopierte Prompts hier einfügen …'))
        rs.addWidget(self.generator, 2)
        self.generator_copy = button(tr('VOLLSTÄNDIGEN PROMPT KOPIEREN'), "copy", variant="primary")
        rs.addWidget(self.generator_copy)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 5)
        splitter.setStretchFactor(1, 4)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)
        self.status = label("", Col.TEXT_DIM, 12)
        layout.addWidget(self.status)

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.render)
        menu.clicked.connect(self.back.emit)
        self.search_edit.textChanged.connect(self.search_changed)
        self.reset.clicked.connect(self.clear_search)
        self.expand.clicked.connect(lambda: self.set_all(True))
        self.collapse.clicked.connect(lambda: self.set_all(False))
        self.tree.itemExpanded.connect(self.sync_controls)
        self.tree.itemCollapsed.connect(self.sync_controls)
        self.tree.currentItemChanged.connect(self.selection_changed)
        self.add.clicked.connect(self.add_prompt)
        self.copy.clicked.connect(self.copy_prompt)
        self.delete_prompt.clicked.connect(lambda: self.remove(False))
        self.delete_category.clicked.connect(lambda: self.remove(True))
        self.generator.textChanged.connect(self.sync_generator)
        self.generator_copy.clicked.connect(self.copy_generator)
        self.sync_generator()
        self.sync_controls()

    def showEvent(self, event):
        super().showEvent(event)
        self.reload(keep=self.open_names())

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def reload(self, keep=()):
        self.timer.stop()
        try:
            self.data = directory.load()
            self.loaded = True
            self.status.setText(tr('BEREIT · ÄNDERUNGEN WERDEN DIREKT IN DER JSON-PROJEKTDATEI GESPEICHERT'))
        except ERRORS as exc:
            self.data = []
            self.loaded = False
            self.status.setText((tr('DATEIFEHLER – BEARBEITUNG GESPERRT: ') + f'{exc}'))
        self.search_edit.setEnabled(self.loaded)
        self.add.setEnabled(self.loaded)
        self.total.setText((f"{sum((len(g['prompts']) for g in self.data))}" + tr(' KURZPROMPTS  ·  ') + f'{len(self.data)}' + tr(' KATEGORIEN')))
        self.render(keep=keep)

    def search_changed(self, *_):
        self.timer.start()
        self.sync_controls()

    def clear_search(self):
        self.search_edit.clear()
        self.timer.stop()
        self.render()
        self.search_edit.setFocus()

    def open_names(self):
        return [self.tree.topLevelItem(i).data(0, ROLE)[0] for i in range(self.tree.topLevelItemCount())
                if self.tree.topLevelItem(i).isExpanded()]

    def render(self, *, keep=None):
        self.timer.stop()
        query = self.search_edit.text()
        results = directory.search(self.data, query)
        total = sum(len(entries) for _, entries in results)
        auto_open = keep is None and bool(query.strip()) and total <= 80
        keep = () if keep is None else keep
        self._building = True
        selected = self.selected()
        self.tree.setUpdatesEnabled(False)
        try:
            self.tree.clear()
            for name, entries in results:
                group = QTreeWidgetItem([f"{name}  ·  {len(entries)}"])
                group.setData(0, ROLE, (name, None))
                group.setForeground(0, QBrush(Col.ORANGE))
                group.setFont(0, font(13, QFont.Weight.Bold, 0.3))
                group.setToolTip(0, name)
                children = []
                for entry in entries:
                    child = QTreeWidgetItem([entry["prompt"]])
                    child.setData(0, ROLE, (name, entry["prompt"]))
                    child.setToolTip(0, entry["prompt"])
                    children.append(child)
                group.addChildren(children)
                self.tree.addTopLevelItem(group)
                group.setExpanded(auto_open or name in keep)
                if selected[0] == name:
                    if selected[1] is None:
                        self.tree.setCurrentItem(group)
                    elif group.isExpanded():
                        for child in children:
                            if child.data(0, ROLE)[1] == selected[1]:
                                self.tree.setCurrentItem(child)
                                break
        finally:
            self.tree.setUpdatesEnabled(True)
            self._building = False
        self.count.setText((f'{total}' + tr(' KURZPROMPTS · ') + f'{len(results)}' + tr(' KATEGORIEN')) if results else tr('KEINE KURZPROMPTS GEFUNDEN'))
        self.selection_changed()
        self.sync_controls()

    def set_all(self, expand):
        self._building = True
        self.tree.setUpdatesEnabled(False)
        try:
            if expand:
                self.tree.expandAll()
            else:
                self.tree.collapseAll()
        finally:
            self.tree.setUpdatesEnabled(True)
            self._building = False
        self.sync_controls()

    def selected(self):
        item = self.tree.currentItem()
        return item.data(0, ROLE) if item else (None, None)

    def selection_changed(self, *_):
        if self._building:
            return
        name, prompt = self.selected()
        entry = next((p for group in self.data if group["name"] == name
                      for p in group["prompts"] if p["prompt"] == prompt), None)
        self.command.setText(entry["prompt"] if entry else "")
        self.description.setPlainText(entry["description"] if entry else "")
        self.sync_controls()

    def sync_controls(self, *_):
        if self._building:
            return
        count = self.tree.topLevelItemCount()
        expandable = [self.tree.topLevelItem(i) for i in range(count) if self.tree.topLevelItem(i).childCount()]
        pending = self.timer.isActive()
        self.reset.setEnabled(self.loaded and bool(self.search_edit.text()))
        self.expand.setEnabled(self.loaded and not pending and any(not item.isExpanded() for item in expandable))
        self.collapse.setEnabled(self.loaded and not pending and any(item.isExpanded() for item in expandable))
        name, prompt = self.selected()
        self.copy.setEnabled(self.loaded and not pending and prompt is not None)
        self.delete_prompt.setEnabled(self.loaded and not pending and prompt is not None)
        self.delete_category.setEnabled(self.loaded and not pending and name is not None)

    def sync_generator(self):
        self.generator_copy.setEnabled(bool(self.generator.toPlainText()))

    def copy_prompt(self):
        _, text = self.selected()
        if text:
            QGuiApplication.clipboard().setText(text)
            self.status.setText((f'{text}' + tr(' KOPIERT')))

    def copy_generator(self):
        text = self.generator.toPlainText()
        if text:
            QGuiApplication.clipboard().setText(text)
            self.status.setText(tr('VOLLSTÄNDIGER PROMPT KOPIERT'))

    def add_prompt(self):
        if not self.loaded:
            return
        self.timer.stop()
        keep = self.open_names()
        dialog = AddDialog(self, [group["name"] for group in self.data], self.selected()[0])
        if dialog.exec():
            keep.append(dialog.payload["category"])
            with QSignalBlocker(self.search_edit):
                self.search_edit.clear()
            self.reload(keep=keep)
            if self.loaded:
                for i in range(self.tree.topLevelItemCount()):
                    item = self.tree.topLevelItem(i)
                    if item.data(0, ROLE)[0] == dialog.payload["category"]:
                        self.tree.setCurrentItem(item)
                        self.tree.scrollToItem(item)
                        break
                self.status.setText(tr('PROMPT DAUERHAFT GESPEICHERT'))
        else:
            self.render(keep=keep)

    def remove(self, category):
        name, prompt = self.selected()
        if not self.loaded or name is None or (not category and prompt is None):
            return
        group = next(g for g in self.data if g["name"] == name)
        message = (('„' + f'{name}' + tr('“ und alle ') + f"{len(group['prompts'])}" + tr(' enthaltenen Prompts dauerhaft löschen?'))
                   if category else ('„' + f'{prompt}' + tr('“ aus „') + f'{name}' + tr('“ dauerhaft löschen?')))
        confirm = MessageDialog(self, tr('ENDGÜLTIG LÖSCHEN?'), message,
                                [(tr('ABBRECHEN'), "back", False), (tr('LÖSCHEN'), "close", True)])
        confirm.exec()
        if confirm.choice != 1:
            return
        payload = {"action": "deleteCategory" if category else "deletePrompt", "category": name}
        if not category:
            payload["prompt"] = prompt
        keep = self.open_names()
        try:
            directory.commit(payload)
        except ERRORS as exc:
            MessageDialog(self, tr('LÖSCHEN FEHLGESCHLAGEN'), str(exc)).exec()
            return
        self.reload(keep=keep)
        if self.loaded:
            self.status.setText(tr('KATEGORIE UND INHALT DAUERHAFT GELÖSCHT') if category else tr('PROMPT DAUERHAFT GELÖSCHT'))
