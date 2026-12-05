"""PROMPT GENERATOR: Kategorien-Karteikarten und bearbeitbare Promptliste im Metalldesign."""
from __future__ import annotations
from .language import tr

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QGuiApplication, QFont
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
                               QScrollArea, QVBoxLayout, QWidget)

from ..prompt_generator import PromptStore
from .dialogs import MessageDialog
from .frameless import MetalDialog
from .theme import Col, font
from .widgets import MetalButton, Plate


def _label(value: str, *, size: int = 13, color=Col.TEXT, bold: bool = False) -> QLabel:
    label = QLabel(value)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    label.setFont(font(size, QFont.Weight.Bold if bold else QFont.Weight.Medium, 0.3))
    label.setStyleSheet(f"color: {color.name()}; background: transparent;")
    label.setMinimumWidth(0)
    return label


class NewCategoryDialog(MetalDialog):
    def __init__(self, parent: QWidget):
        super().__init__(parent, tr('KATEGORIE ANLEGEN'))
        self.resize(560, 225)
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        layout.addWidget(_label(tr('NAME DER NEUEN KATEGORIE'), color=Col.ORANGE, bold=True))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Kategoriename")
        self.name_edit.setFixedHeight(40)
        layout.addWidget(self.name_edit)
        layout.addStretch(1)
        actions = QHBoxLayout()
        actions.addStretch(1)
        self.cancel_button = MetalButton(tr('ABBRECHEN'), "back", height=40)
        self.add_button = MetalButton(tr('ANLEGEN'), "add", height=40, variant="primary")
        actions.addWidget(self.cancel_button)
        actions.addWidget(self.add_button)
        layout.addLayout(actions)
        self.cancel_button.clicked.connect(self.reject)
        self.add_button.clicked.connect(self._submit)
        self.name_edit.returnPressed.connect(self._submit)

    def _submit(self) -> None:
        if not self.name_edit.text().strip():
            MessageDialog(self, tr('HINWEIS'), tr('Bitte einen Kategorienamen eingeben.')).exec()
            return
        self.accept()


class NewPromptDialog(MetalDialog):
    def __init__(self, parent: QWidget, names: list[str], selected: str | None = None):
        super().__init__(parent, tr('PROMPT HINZUFÜGEN'))
        self.resize(840, 660)
        self.setMinimumSize(560, 460)
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(9)
        layout.addWidget(_label(tr('KATEGORIE'), color=Col.ORANGE, bold=True))
        self.category_box = QComboBox()
        self.category_box.setStyleSheet("""
            QComboBox { background: #0c0c0e; color: #ece7dd; border: 1px solid #3a3a40;
                padding: 7px 9px; selection-background-color: #ff7a1a; }
            QComboBox::drop-down { width: 25px; background: #29292d; }
            QComboBox QAbstractItemView { background: #151518; color: #ece7dd;
                selection-background-color: #ff7a1a; selection-color: #140a03; }
        """)
        self.category_box.addItems(names)
        if selected is not None and selected in names:
            self.category_box.setCurrentText(selected)
        self.category_box.setFixedHeight(40)
        layout.addWidget(self.category_box)
        layout.addWidget(_label(tr('PROMPT (EIN- ODER MEHRZEILIG, OHNE ZEICHENLIMIT)'), color=Col.ORANGE, bold=True))
        self.prompt_edit = QPlainTextEdit()
        self.prompt_edit.setPlaceholderText(tr('/meinprompt oder mehrzeilige Anweisung …'))
        self.prompt_edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        layout.addWidget(self.prompt_edit, 3)
        layout.addWidget(_label(tr('BESCHREIBUNG'), color=Col.ORANGE, bold=True))
        self.description_edit = QPlainTextEdit()
        self.description_edit.setPlaceholderText(tr('Beschreibung (optional)'))
        self.description_edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        layout.addWidget(self.description_edit, 2)
        actions = QHBoxLayout()
        actions.addStretch(1)
        self.cancel_button = MetalButton(tr('ABBRECHEN'), "back", height=42)
        self.add_button = MetalButton(tr('PROMPT SPEICHERN'), "add", height=42, variant="primary")
        actions.addWidget(self.cancel_button)
        actions.addWidget(self.add_button)
        layout.addLayout(actions)
        self.cancel_button.clicked.connect(self.reject)
        self.add_button.clicked.connect(self._submit)

    def _submit(self) -> None:
        if not self.prompt_edit.toPlainText().strip():
            MessageDialog(self, tr('HINWEIS'), tr('Bitte einen Prompt eingeben.')).exec()
            return
        self.accept()


class PromptWriterDialog(MetalDialog):
    """Nicht-modaler Editor: die Promptliste bleibt für HINZUFÜGEN bedienbar."""

    def __init__(self, parent: QWidget):
        super().__init__(parent, tr('PROMPT SCHREIBEN'))
        self.setModal(False)
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.resize(820, 610)
        self.setMinimumSize(490, 370)
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        layout.addWidget(_label(tr('PROMPT SCHREIBEN'), size=19, color=Col.ORANGE, bold=True))
        layout.addWidget(_label(tr('Mit HINZUFÜGEN einen Prompt exakt an der aktuellen Cursorposition einsetzen.'),
                                color=Col.TEXT_DIM))
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(tr('Prompt hier schreiben oder mit HINZUFÜGEN aus der Liste einsetzen …'))
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        layout.addWidget(self.editor, 1)

    def minimize_window(self) -> None:
        # Der nicht-modale Schreibdialog wird unabhängig vom Hauptfenster minimiert.
        self.showMinimized()

    def insert_prompt(self, prompt: str) -> None:
        cursor = self.editor.textCursor()
        cursor.insertText(prompt)
        self.editor.setTextCursor(cursor)
        self.editor.ensureCursorVisible()
        self.editor.setFocus()


def _prompt_card(page: "PromptPage", item: dict, *, category: str | None = None,
                 delete_index: int | None = None, preview: bool = False) -> Plate:
    """Gemeinsame Bedienzeile für Karteikarten und Suchergebnisse."""
    card = Plate(rivets=False, accent=False)
    outer = QHBoxLayout(card)
    outer.setContentsMargins(14, 12, 14, 12)
    outer.setSpacing(10)
    descriptions = QVBoxLayout()
    descriptions.setSpacing(6)
    if preview and category is not None:
        descriptions.addWidget(_label(category.upper(), size=11, color=Col.STEEL, bold=True))
    prompt = item["prompt"]
    description = item["description"]
    # Für lange Mehrzeiler bleiben Kopieren und Einfügen vollständig; die Suche zeigt
    # eine begrenzte Vorschau, damit einzelne Treffer die Ergebnisliste nicht blockieren.
    shown_prompt = prompt[:500] + "…" if preview and len(prompt) > 500 else prompt
    shown_description = description[:300] + "…" if preview and len(description) > 300 else description
    descriptions.addWidget(_label(shown_prompt, size=15, color=Col.ORANGE_HOT, bold=True))
    descriptions.addWidget(_label(shown_description or tr('Keine Beschreibung vorhanden.'),
                                   color=Col.TEXT if description else Col.TEXT_DIM))
    outer.addLayout(descriptions, 1)
    buttons = QVBoxLayout()
    buttons.setSpacing(6)
    copy_button = MetalButton(tr('KOPIEREN'), "copy", height=34, font_px=11)
    insert_button = MetalButton(tr('HINZUFÜGEN'), "add", height=34, font_px=11)
    copy_button.clicked.connect(lambda _=False, text=prompt: page.copy_prompt(text))
    insert_button.clicked.connect(lambda _=False, text=prompt: page.insert_prompt(text))
    buttons.addWidget(copy_button)
    buttons.addWidget(insert_button)
    if delete_index is not None and category is not None:
        delete_button = MetalButton(tr('LÖSCHEN'), "close", height=34, font_px=11, variant="danger")
        delete_button.setEnabled(page.edit_enabled)
        delete_button.clicked.connect(lambda _=False, cat=category, idx=delete_index:
                                      page.remove_prompt(cat, idx))
        buttons.addWidget(delete_button)
    buttons.addStretch(1)
    outer.addLayout(buttons)
    return card


class CategoryCard(Plate):
    """Karteikarte: ihre Zeilen werden erst beim Öffnen erstellt."""

    def __init__(self, page: "PromptPage", category: dict):
        super().__init__(rivets=False, accent=True)
        self.page = page
        self.category = category
        self._built = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(9, 8, 9, 9)
        layout.setSpacing(6)
        count = len(category["prompts"])
        self.header = MetalButton(f"{category['name'].upper()}   ·   {count} PROMPTS", "down",
                                  height=48, font_px=14, checkable=True, align_left=True)
        self.header.setToolTip(tr('Kategorie aufklappen oder einklappen'))
        layout.addWidget(self.header)
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(7, 5, 7, 8)
        self.content_layout.setSpacing(8)
        self.content.setVisible(False)
        layout.addWidget(self.content)
        self.header.toggled.connect(self._toggle)

    def _toggle(self, expanded: bool) -> None:
        if expanded and not self._built:
            self._populate()
        self.header.set_icon("up" if expanded else "down")
        self.content.setVisible(expanded)

    def _populate(self) -> None:
        prompts = self.category["prompts"]
        if not prompts:
            self.content_layout.addWidget(_label(tr('NOCH KEINE PROMPTS IN DIESER KATEGORIE'), color=Col.TEXT_DIM))
        for index, item in enumerate(prompts):
            self.content_layout.addWidget(_prompt_card(self.page, item,
                                                       category=self.category["name"],
                                                       delete_index=index))
        self._built = True


class PromptPage(QWidget):
    back = Signal()
    SEARCH_BATCH = 40

    def __init__(self, parent=None):
        super().__init__(parent)
        self.load_error: str | None = None
        try:
            self.store = PromptStore()
        except (OSError, ValueError, TypeError) as exc:
            self.load_error = str(exc)
            self.store = PromptStore(defaults_only=True)
        self.edit_enabled = self.load_error is None
        self._writer: PromptWriterDialog | None = None
        self._shown_results = self.SEARCH_BATCH
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        top = Plate()
        tools = QHBoxLayout(top)
        tools.setContentsMargins(18, 10, 18, 10)
        tools.setSpacing(9)
        self.menu_button = MetalButton(tr('MENÜ'), "back", height=40)
        tools.addWidget(self.menu_button)
        tools.addWidget(_label("PROMPT GENERATOR", size=22, color=Col.ORANGE, bold=True), 1)
        self.category_button = MetalButton(tr('KATEGORIE ANLEGEN'), "add", height=40, font_px=12)
        self.prompt_button = MetalButton(tr('PROMPT HINZUFÜGEN'), "add", height=40, font_px=12,
                                        variant="primary")
        self.write_button = MetalButton(tr('SCHREIBEN'), "file", height=40, font_px=12)
        self.category_button.setEnabled(self.edit_enabled)
        self.prompt_button.setEnabled(self.edit_enabled)
        tools.addWidget(self.category_button)
        tools.addWidget(self.prompt_button)
        tools.addWidget(self.write_button)
        layout.addWidget(top)

        search_plate = Plate(rivets=False, accent=True)
        search_row = QHBoxLayout(search_plate)
        search_row.setContentsMargins(14, 10, 14, 10)
        search_row.setSpacing(10)
        search_row.addWidget(_label(tr('PROMPTS SUCHEN'), color=Col.ORANGE, bold=True))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(tr('Prompt oder Beschreibung durchsuchen …'))
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setFixedHeight(40)
        search_row.addWidget(self.search_edit, 1)
        layout.addWidget(search_plate)

        self.search_panel = Plate(rivets=False, accent=True)
        panel_layout = QVBoxLayout(self.search_panel)
        panel_layout.setContentsMargins(12, 10, 12, 10)
        panel_layout.setSpacing(7)
        self.search_status = _label("", size=12, color=Col.ORANGE, bold=True)
        panel_layout.addWidget(self.search_status)
        self.result_scroll = QScrollArea()
        self.result_scroll.setWidgetResizable(True)
        self.result_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self.result_scroll.setMaximumHeight(340)
        self.result_scroll.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        self.result_body = QWidget()
        self.result_layout = QVBoxLayout(self.result_body)
        self.result_layout.setContentsMargins(0, 0, 3, 0)
        self.result_layout.setSpacing(7)
        self.result_scroll.setWidget(self.result_body)
        panel_layout.addWidget(self.result_scroll)
        self.more_button = MetalButton(tr('WEITERE TREFFER'), "down", height=34, font_px=11)
        panel_layout.addWidget(self.more_button)
        self.search_panel.setVisible(False)
        layout.addWidget(self.search_panel)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        self.scroll_body = QWidget()
        self.cards_layout = QVBoxLayout(self.scroll_body)
        self.cards_layout.setContentsMargins(0, 0, 3, 0)
        self.cards_layout.setSpacing(9)
        self.scroll.setWidget(self.scroll_body)
        layout.addWidget(self.scroll, 1)
        self.status = _label("", color=Col.TEXT_DIM, size=11)
        layout.addWidget(self.status)
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(120)
        self.search_timer.timeout.connect(self._render_search)
        self.search_edit.textChanged.connect(self._search_changed)
        self.more_button.clicked.connect(self._more_results)
        self.menu_button.clicked.connect(self.back.emit)
        self.category_button.clicked.connect(self.create_category)
        self.prompt_button.clicked.connect(self.create_prompt)
        self.write_button.clicked.connect(self.open_writer)
        self._refresh()

    def _refresh(self, expand: str | None = None) -> None:
        # Nur die betroffene Kategorie ersetzen; alle anderen Karten und ihr
        # Aufklappzustand bleiben erhalten. Die erste Ansicht wird normal aufgebaut.
        categories = self.store.sorted_categories()
        if expand is None:
            while self.cards_layout.count():
                child = self.cards_layout.takeAt(0)
                if child.widget():
                    child.widget().hide()
                    child.widget().deleteLater()
            for category in categories:
                self.cards_layout.addWidget(CategoryCard(self, category))
            self.cards_layout.addStretch(1)
        else:
            for position in range(self.cards_layout.count() - 1):
                old = self.cards_layout.itemAt(position).widget()
                if isinstance(old, CategoryCard) and old.category["name"] == expand:
                    self.cards_layout.takeAt(position)
                    old.hide()
                    old.deleteLater()
                    break
            for position, category in enumerate(categories):
                if category["name"] == expand:
                    card = CategoryCard(self, category)
                    self.cards_layout.insertWidget(position, card)
                    card.header.setChecked(True)
                    break
        total = sum(len(cat["prompts"]) for cat in self.store.categories)
        self.status.setText((f'{len(self.store.categories)}' + tr(' KATEGORIEN  ·  ') + f'{total}' + ' PROMPTS')
                            + (tr('  ·  DATEIFEHLER – BEARBEITUNG GESPERRT') if self.load_error else ""))
        if self.search_edit.text().strip():
            self._shown_results = self.SEARCH_BATCH
            self.search_timer.stop()
            self._render_search()

    def _search_changed(self, _value: str) -> None:
        self.search_timer.stop()
        self._shown_results = self.SEARCH_BATCH
        self.more_button.setEnabled(False)
        if not self.search_edit.text().strip():
            self.search_panel.setVisible(False)
        else:
            self.search_timer.start()

    def _more_results(self) -> None:
        if self.search_timer.isActive():
            return
        self._shown_results += self.SEARCH_BATCH
        self._render_search(append=True)

    def _render_search(self, *, append: bool = False) -> None:
        query = self.search_edit.text().strip()
        if not query:
            self.search_panel.setVisible(False)
            return
        # Jede Suche wird direkt über die aktuelle Promptliste ausgeführt.
        matches = self.store.search(query)
        start = 0
        if append and self.result_layout.count() and matches:
            # Nur den abschließenden Stretch entfernen; bestehende Treffer bleiben sichtbar.
            start = self.result_layout.count() - 1
            self.result_layout.takeAt(start)
        else:
            while self.result_layout.count():
                child = self.result_layout.takeAt(0)
                if child.widget():
                    child.widget().hide()
                    child.widget().deleteLater()
        visible_matches = matches[:self._shown_results]
        for category, item in visible_matches[start:]:
            self.result_layout.addWidget(_prompt_card(self, item, category=category, preview=True))
        if not matches:
            self.result_layout.addWidget(_label(tr('KEINE PASSENDEN PROMPTS GEFUNDEN'), color=Col.TEXT_DIM))
        self.result_layout.addStretch(1)
        self.search_status.setText((tr('SUCHERGEBNISSE  ·  ') + f'{len(matches)}' + tr(' TREFFER'))
                                   + (('  ·  ' + f'{len(visible_matches)}' + tr(' ANGEZEIGT')) if len(matches) > len(visible_matches) else ""))
        self.more_button.setVisible(len(matches) > len(visible_matches))
        self.more_button.setEnabled(len(matches) > len(visible_matches))
        self.search_panel.setVisible(True)

    def open_writer(self) -> None:
        if self._writer is None:
            writer = PromptWriterDialog(self)
            self._writer = writer
            writer.finished.connect(lambda _result, dialog=writer: self._writer_closed(dialog))
        self._writer.show()
        self._writer.raise_()
        self._writer.activateWindow()
        self._writer.editor.setFocus()

    def _writer_closed(self, dialog: PromptWriterDialog) -> None:
        if self._writer is dialog:
            self._writer = None
        dialog.deleteLater()

    def insert_prompt(self, value: str) -> None:
        if self._writer is None:
            self.open_writer()
        else:
            self._writer.show()
            self._writer.raise_()
            self._writer.activateWindow()
        if self._writer is not None:
            self._writer.insert_prompt(value)
            self.status.setText(tr('PROMPT AN DER CURSORPOSITION HINZUGEFÜGT'))

    def hideEvent(self, event) -> None:
        if self._writer is not None:
            self._writer.close()
        super().hideEvent(event)

    def copy_prompt(self, value: str) -> None:
        QGuiApplication.clipboard().setText(value)
        self.status.setText(tr('PROMPT VOLLSTÄNDIG IN DIE ZWISCHENABLAGE KOPIERT'))

    def create_category(self) -> None:
        if not self.edit_enabled:
            return
        dialog = NewCategoryDialog(self)
        if not dialog.exec():
            return
        name = dialog.name_edit.text().strip()
        try:
            self.store.add_category(name)
        except (OSError, ValueError) as exc:
            MessageDialog(self, tr('KATEGORIE KONNTE NICHT GESPEICHERT WERDEN'), str(exc)).exec()
            return
        self._refresh(expand=name)

    def create_prompt(self) -> None:
        if not self.edit_enabled:
            return
        categories = [cat["name"] for cat in self.store.sorted_categories()]
        if not categories:
            MessageDialog(self, tr('HINWEIS'), tr('Bitte zuerst eine Kategorie anlegen.')).exec()
            return
        dialog = NewPromptDialog(self, categories)
        if not dialog.exec():
            return
        name = dialog.category_box.currentText()
        prompt = dialog.prompt_edit.toPlainText()
        description = dialog.description_edit.toPlainText()
        try:
            self.store.add_prompt(name, prompt, description)
        except (OSError, ValueError) as exc:
            MessageDialog(self, tr('PROMPT KONNTE NICHT GESPEICHERT WERDEN'), str(exc)).exec()
            return
        self._refresh(expand=name)

    def remove_prompt(self, name: str, index: int) -> None:
        if not self.edit_enabled:
            return
        prompt = next(cat for cat in self.store.categories if cat["name"] == name)["prompts"][index]["prompt"]
        confirm = MessageDialog(self, tr('PROMPT LÖSCHEN'),
                                (tr('Diesen Prompt aus „') + f'{name}' + tr('“ löschen?\n\n') + f'{prompt[:160]}')
                                + ("…" if len(prompt) > 160 else ""),
                                [(tr('ABBRECHEN'), "back", False), (tr('LÖSCHEN'), "close", True)])
        confirm.exec()
        if confirm.choice != 1:
            return
        try:
            self.store.delete_prompt(name, index)
        except (OSError, ValueError) as exc:
            MessageDialog(self, tr('PROMPT KONNTE NICHT GELÖSCHT WERDEN'), str(exc)).exec()
            return
        self._refresh(expand=name)
