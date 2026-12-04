"""Tests: AUFLÖSUNG (Skalierung, Speicherung, Dialog), SCHLIESSEN-Verhalten und TABLEVIEWER-Umbruch."""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from letz_fetz import display

if sys.platform != "win32" and not os.environ.get("DISPLAY"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtGui import QFontMetricsF
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from letz_fetz.gui.theme import init_theme
    from letz_fetz.gui.main_window import MainWindow
    from letz_fetz.gui import dialogs as D
    from letz_fetz.masseffect_table import TableData
    HAS_QT = True
except (ImportError, OSError):
    HAS_QT = False


class DisplayMathTests(unittest.TestCase):
    def test_scale_factor_and_exact_physical_size(self):
        self.assertAlmostEqual(display.scale_for((1240, 820)), 1.0)
        self.assertAlmostEqual(display.scale_for((1920, 1080)), 1080 / 820)
        self.assertAlmostEqual(display.scale_for((1280, 720)), 720 / 820)
        self.assertAlmostEqual(display.scale_for((1024, 768)), 1024 / 1240)
        for resolution in display.RESOLUTIONS:
            with self.subTest(resolution=resolution):
                s = display.scale_for(resolution)
                width, height = display.logical_size(resolution)
                # Basislayout passt immer vollständig hinein …
                self.assertGreaterEqual(width, display.BASE_WIDTH - 1)
                self.assertGreaterEqual(height, display.BASE_HEIGHT - 1)
                # … und logische Größe × Faktor ergibt die gewählten physischen Pixel (±1 Rundung).
                self.assertLessEqual(abs(width * s - resolution[0]), 1.0)
                self.assertLessEqual(abs(height * s - resolution[1]), 1.0)

    def test_save_load_roundtrip_and_invalid_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "einstellungen.json"
            self.assertIsNone(display.load_resolution(path))
            display.save_resolution((1920, 1080), path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"aufloesung": "1920x1080"})
            self.assertEqual(display.load_resolution(path), (1920, 1080))
            display.save_resolution(None, path)
            self.assertIsNone(display.load_resolution(path))
            self.assertFalse(path.with_name(path.name + ".tmp").exists())
            for broken in ("", "{", '{"aufloesung": "999x1"}', '{"aufloesung": 5}', "[]"):
                path.write_text(broken, encoding="utf-8")
                self.assertIsNone(display.load_resolution(path), broken)

    def test_environment_set_and_restored(self):
        keys = ("QT_SCALE_FACTOR", "QT_ENABLE_HIGHDPI_SCALING")
        before = {key: os.environ.get(key) for key in keys}
        try:
            display.apply_environment((1920, 1080))
            self.assertEqual(os.environ["QT_ENABLE_HIGHDPI_SCALING"], "0")
            self.assertAlmostEqual(float(os.environ["QT_SCALE_FACTOR"]), 1080 / 820, places=5)
            display.apply_environment(None)
            self.assertEqual({key: os.environ.get(key) for key in keys}, display.original_environment())
        finally:
            for key, value in before.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


class PromptDataTests(unittest.TestCase):
    def test_defaults_complete_and_alphabetical(self):
        from letz_fetz.prompt_generator import PromptStore
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "prompts.json"
            store = PromptStore(path)
            self.assertFalse(path.exists())
            from letz_fetz.prompt_generator import prompt_identity, category_sort_key
            self.assertEqual(len(store.categories), 52)
            self.assertEqual(sum(len(c["prompts"]) for c in store.categories), 814)
            names = [c["name"] for c in store.sorted_categories()]
            self.assertEqual(names, sorted(names, key=category_sort_key))
            self.assertEqual(names[0], "Aufmerksamkeit und Interaktion")
            identities = [prompt_identity(i["prompt"]) for c in store.categories for i in c["prompts"]]
            self.assertEqual(len(identities), len(set(identities)))
            by_name = {c["name"]: c["prompts"] for c in store.categories}
            self.assertIn("/humanize", [i["prompt"] for i in by_name["Diverse"]])
            self.assertIn("/typographyposter", [i["prompt"] for i in by_name["Design und Grafik"]])
            self.assertIn("1. Wie lautet der Json des Bildes? 2. Erstelle mein Bild auf Basis des JSON neu!",
                          [i["prompt"] for i in by_name["Diverse"]])
            for category, command in (("Visuelle Gestaltung und Szenenerstellung", "/gravityDefying"),
                                      ("Werbestrategie", "/adstrategy"),
                                      ("Kameraperspektiven und Aufnahmewinkel", "/frontview"),
                                      ("Bildgestaltung und Stile", "/3dcgi"),
                                      ("Bildformate", "/9/16"),
                                      ("Meta-Prompts", "X10Think"),
                                      ("Technische Visualisierung und Infografiken", "/DIAGRAM"),
                                      ("Prompt-Kombinationen", "/oneTake /revealShot")):
                with self.subTest(command=command):
                    self.assertTrue(any(name == category and item["prompt"] == command
                                        for name, item in store.search(command)))
            with self.assertRaises(ValueError):
                store.add_prompt("Werbetexte", "/ADCOPY", "Duplikat")
            self.assertFalse(path.exists())

    def test_modify_persist_delete_long_multiline_and_reject_invalid(self):
        from letz_fetz.prompt_generator import PromptStore
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "prompts.json"
            store = PromptStore(path)
            store.add_category("Ätherisches")
            self.assertIn("Ätherisches", [c["name"] for c in store.sorted_categories()])
            long_prompt = "  Erste Zeile\n" + "X" * 100_000 + "\nLetzte Zeile  \n"
            store.add_prompt("Ätherisches", long_prompt, "Beschreibung\nzweite Zeile")
            saved = PromptStore(path)
            self.assertEqual(saved.categories[-1]["prompts"][0]["prompt"], long_prompt)
            self.assertEqual(saved.categories[-1]["prompts"][0]["description"], "Beschreibung\nzweite Zeile")
            saved.delete_prompt("Ätherisches", 0)
            self.assertEqual(PromptStore(path).categories[-1]["prompts"], [])
            self.assertFalse(path.with_name(path.name + ".tmp").exists())
            with self.assertRaises(ValueError):
                store.add_category("äTHERISCHES")
            with self.assertRaises(ValueError):
                store.add_prompt("Ätherisches", " \n ", "")
            with self.assertRaises(ValueError):
                store.delete_prompt("Ätherisches", 23)
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(ValueError):
                PromptStore(path)


@unittest.skipUnless(HAS_QT, "PySide6 oder ursprüngliches TerminTool nicht verfügbar")
class QtWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        init_theme(cls.app)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = Path(self.tmp.name) / "einstellungen.json"
        self.patch_file = patch.object(display, "SETTINGS_FILE", self.settings)
        self.patch_file.start()
        self.window = MainWindow()

    def tearDown(self):
        self.window.close()
        self.patch_file.stop()
        self.tmp.cleanup()

    def test_resolution_button_before_min(self):
        bar = self.window.title_bar
        layout = bar.layout()
        widgets = [layout.itemAt(i).widget() for i in range(layout.count()) if layout.itemAt(i).widget()]
        self.assertEqual([w.text() for w in widgets], ["AUFLÖSUNG", "MIN", "VOLLBILD", "SCHLIESSEN"])
        dialog = D.MessageDialog(self.window, "TEST", "Text")
        self.assertIsNone(dialog.title_bar.btn_res)            # nur im Hauptfenster
        dialog.close()

    def test_saved_resolution_sets_window_size(self):
        display.save_resolution((1920, 1080))
        window = MainWindow()
        try:
            free = window.screen().availableGeometry()
            width, height = display.logical_size((1920, 1080))
            self.assertEqual(window.width(), max(window.minimumWidth(), min(width, free.width())))
            self.assertEqual(window.height(), max(window.minimumHeight(), min(height, free.height())))
            self.assertIn("1920 × 1080", window.title_bar.btn_res.toolTip())
        finally:
            window.close()

    def test_resolution_dialog_saves_and_offers_restart(self):
        def choose(dialog):
            dialog.group.button(display.RESOLUTIONS.index((1600, 900)) + 1).click()
            dialog.btn_apply.click()
            return 1

        with patch.object(D.ResolutionDialog, "exec", new=choose), \
                patch.object(D.MessageDialog, "exec", return_value=1) as message, \
                patch.object(MainWindow, "restart") as restart:
            self.window.title_bar.btn_res.click()
        self.assertEqual(display.load_resolution(), (1600, 900))
        self.assertEqual(self.window.resolution, (1600, 900))
        self.assertTrue(message.called)
        restart.assert_not_called()                        # choice -1 (SPÄTER bzw. geschlossen)

    def test_close_button_returns_from_every_tool_and_quits_only_on_start(self):
        from letz_fetz import config as C
        bar = self.window.title_bar
        for mode in (C.MODE_COMPRESS, C.MODE_CONVERT, C.MODE_BOTH, C.MODE_TERMIN,
                     C.MODE_MASSEFFECT_CALC, C.MODE_MASSEFFECT_TABLE, C.MODE_PROMPT_GENERATOR):
            with self.subTest(mode=mode), patch.object(MainWindow, "close") as close:
                self.window.open_mode(mode)
                self.assertIsNot(self.window.stack.currentWidget(), self.window.start_page)
                bar.btn_close.click()
                self.assertIs(self.window.stack.currentWidget(), self.window.start_page)
                self.assertEqual(bar._title, C.APP_TITLE.upper())
                close.assert_not_called()
        with patch.object(MainWindow, "close") as close:
            bar.btn_close.click()
            close.assert_called_once()

    def test_prompt_generator_navigation_copy_forms_and_delete(self):
        from letz_fetz import config as C
        from letz_fetz.gui.prompt_page import NewCategoryDialog, NewPromptDialog
        from letz_fetz.gui.widgets import MetalButton
        from PySide6.QtGui import QGuiApplication

        page = self.window.prompt_page
        page.store.path = Path(self.tmp.name) / "prompts.json"
        self.window.start_page.tiles[6].click()
        self.assertIs(self.window.stack.currentWidget(), page)
        self.assertEqual(self.window.start_page.tiles[6].square_rect().width(), 100)
        cards = [page.cards_layout.itemAt(i).widget()
                 for i in range(len(page.store.categories))]
        self.assertEqual(len(cards), 52)
        self.assertFalse(cards[0]._built)
        cards[0].header.click()
        self.assertTrue(cards[0]._built)
        buttons = cards[0].findChildren(MetalButton)
        copy = next(btn for btn in buttons if btn.text() == "KOPIEREN")
        expected = page.store.sorted_categories()[0]["prompts"][0]["prompt"]
        copy.click()
        self.assertEqual(QGuiApplication.clipboard().text(), expected)

        def new_category(dialog):
            dialog.name_edit.setText("Neue Testkategorie")
            return 1

        with patch.object(NewCategoryDialog, "exec", new=new_category):
            page.category_button.click()
        self.assertTrue(page.store.path.exists())
        self.assertIn("Neue Testkategorie", [c["name"] for c in page.store.categories])

        def new_prompt(dialog):
            dialog.category_box.setCurrentText("Neue Testkategorie")
            dialog.prompt_edit.setPlainText("Erste Zeile\nZweite Zeile")
            dialog.description_edit.setPlainText("Mehrzeilig")
            return 1

        with patch.object(NewPromptDialog, "exec", new=new_prompt):
            page.prompt_button.click()
        self.assertEqual(page.store.categories[-1]["prompts"][0]["prompt"],
                         "Erste Zeile\nZweite Zeile")

        def accept_delete(dialog):
            dialog.choice = 1
            return 1

        with patch.object(D.MessageDialog, "exec", new=accept_delete):
            page.remove_prompt("Neue Testkategorie", 0)
        self.assertEqual(page.store.categories[-1]["prompts"], [])
        self.assertEqual(self.window.title_bar._title, f"{C.APP_NAME} · PROMPT GENERATOR")
        self.window.title_bar.btn_close.click()
        self.assertIs(self.window.stack.currentWidget(), self.window.start_page)

    def test_close_button_during_processing_stays_on_work_page(self):
        from letz_fetz import config as C
        self.window.open_mode(C.MODE_COMPRESS)
        with patch.object(type(self.window.work_page), "busy", return_value=True), \
                patch.object(D.MessageDialog, "exec", return_value=1) as message, \
                patch.object(MainWindow, "close") as close:
            self.window.title_bar.btn_close.click()
        self.assertIs(self.window.stack.currentWidget(), self.window.work_page)
        self.assertTrue(message.called)
        close.assert_not_called()

    def test_tableviewer_wraps_long_values_without_scrollbars(self):
        page = self.window.table_page
        self.window.show()
        self.window.open_mode("masseffect_table")
        long_value = "Langer Wert mit vielen Wörtern " * 12 + "X" * 400
        rows = [["kurz", long_value, "Zeile 1\nZeile 2\nZeile 3"] for _ in range(30)]
        page.install_data(TableData(["A", "B", "C"], rows, "Semikolon"), "lang.csv")
        for _ in range(100):
            QTest.qWait(10)
            if page._fit_state is None and page._fit_timer.remainingTime() < 0:
                break
        table = page.table
        self.assertFalse(table.horizontalScrollBar().isVisible())
        self.assertFalse(table.verticalScrollBar().isVisible())
        self.assertLessEqual(sum(table.columnWidth(c) for c in range(3)), table.viewport().width())
        line = QFontMetricsF(table.font()).height()
        self.assertGreater(table.rowHeight(0), 6 * line)   # langer Wert über viele Zeilen
        # vollständige Höhe: mindestens so hoch wie der zeichenweise umbrochene Text
        from letz_fetz.gui.masseffect_pages import _CELL_PAD_X, _wrapped_layout
        needed = _wrapped_layout(long_value, table.font(), table.columnWidth(1) - 2 * _CELL_PAD_X)[1]
        self.assertGreaterEqual(table.rowHeight(0), needed)
        self.assertGreaterEqual(table.rowHeight(0), 3 * line)
        table.setColumnHidden(1, True)
        for _ in range(100):
            QTest.qWait(10)
            if page._fit_state is None and page._fit_timer.remainingTime() < 0:
                break
        self.assertLess(table.rowHeight(0), 6 * line)      # nur noch drei Zeilen aus Spalte C


if __name__ == "__main__":
    unittest.main()
