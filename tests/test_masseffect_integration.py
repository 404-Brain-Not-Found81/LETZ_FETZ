"""Funktionstests der nativen MASSEFFECT-Integration und der beiden Rechenkerne."""
from __future__ import annotations

import os
from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from letz_fetz.masseffect_calc import calculate, decimal_string, parse_decimal
from letz_fetz.masseffect_table import TableData, detect_delimiter, load_table, parse_table

if sys.platform != "win32" and not os.environ.get("DISPLAY"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtWidgets import QApplication, QCheckBox
    from PySide6.QtCore import Qt
    from letz_fetz.gui.theme import init_theme
    from letz_fetz.gui.main_window import MainWindow
    from letz_fetz.gui.masseffect_pages import _HitDialog
    HAS_QT = True
except (ImportError, OSError):
    HAS_QT = False


class CalculatorMathTests(unittest.TestCase):
    def test_all_operators_and_truncating_division(self):
        self.assertEqual(calculate("add", 12, 4), ("16", 16))
        self.assertEqual(calculate("sub", 12, 20), ("-8", -8))
        self.assertEqual(calculate("mul", -12, 4), ("-48", -48))
        self.assertEqual(calculate("div", -17, 5),
                         ("QUOTIENT: -3\nREST:     -2\n\nCHECK: q*b + r = -17", -3))
        self.assertEqual(calculate("div", 17, -5)[1], -3)
        self.assertEqual(calculate("div", -17, -5)[1], 3)
        with self.assertRaisesRegex(ValueError, "Division durch 0"):
            calculate("div", 1, 0)

    def test_exact_decimal_input_and_extreme_length(self):
        self.assertEqual(parse_decimal(" - 12\n3\t"), -123)
        for invalid in ("", "12.4", "0xFF", "1e2", "abc", "²", "12_3"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse_decimal(invalid)
        digits = "1234567890" * 600
        self.assertEqual(decimal_string(parse_decimal(digits)), digits)
        self.assertEqual(decimal_string(calculate("add", parse_decimal(digits), 1)[1]),
                         digits[:-1] + "1")


class TableParsingTests(unittest.TestCase):
    def test_delimiters_and_headers(self):
        for delim, name in ((",", "Komma"), (";", "Semikolon"), ("|", "Pipe"), ("\t", "Tab"), ("  ", "Mehrere Leerzeichen")):
            with self.subTest(delimiter=delim):
                table = parse_table(f"NAME{delim}ALTER\nAnna{delim}29\nBert{delim}35\n")
                self.assertEqual(table.delimiter_name, name)
                self.assertEqual(table.headers, ["NAME", "ALTER"])
                self.assertEqual(table.rows, [["Anna", "29"], ["Bert", "35"]])

    def test_quoted_cells_multiline_and_repeated_header(self):
        result = parse_table('Name;Alter\n"Müller; Max";22\nName;Alter\n"Text\nMehrzeilig";35\n')
        self.assertEqual(result.headers, ["Name", "Alter"])
        self.assertEqual(result.rows, [["Müller; Max", "22"], ["Text\nMehrzeilig", "35"]])

    def test_load_encoding_and_empty_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "quelle.csv"
            path.write_bytes("Name;Wert\nGröße;11\n".encode("cp1252"))
            self.assertEqual(load_table(path).rows, [["Größe", "11"]])
            path.write_bytes(b"")
            self.assertEqual(load_table(path).rows, [])

    def test_original_html_sources_in_complete_project(self):
        class References(HTMLParser):
            def __init__(self):
                super().__init__()
                self.local_paths = []

            def handle_starttag(self, _tag, attrs):
                for attr, value in attrs:
                    if attr in ("src", "href") and value and "://" not in value:
                        self.local_paths.append(value)

        root = Path(__file__).resolve().parents[1]
        for project in ("CALCULATOR", "TABLEVIEWER"):
            folder = root / project
            self.assertTrue((folder / "Rechner.html").is_file())
            self.assertTrue((folder / "README.md").is_file())
            self.assertTrue((folder / "js" / "init.js").is_file())
            self.assertTrue((folder / "assets" / "icons" / "favicon.ico").is_file())
            parser = References()
            parser.feed((folder / "Rechner.html").read_text(encoding="utf-8"))
            self.assertGreater(len(parser.local_paths), 10)
            for local_path in parser.local_paths:
                self.assertTrue((folder / local_path).is_file(), f"{project}: {local_path}")


@unittest.skipUnless(HAS_QT, "PySide6 oder ursprüngliches TerminTool nicht verfügbar")
class QtMasseffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        init_theme(cls.app)

    def setUp(self):
        self.window = MainWindow()

    def tearDown(self):
        self.window.close()

    def test_seven_start_buttons_and_native_navigation(self):
        from letz_fetz import config as C
        self.assertEqual(len(self.window.start_page.tiles), 7)
        self.window.start_page.tiles[4].click()
        self.assertIs(self.window.stack.currentWidget(), self.window.calc_page)
        self.window.calc_page.back.emit()
        self.assertIs(self.window.stack.currentWidget(), self.window.start_page)
        self.window.start_page.tiles[5].click()
        self.assertIs(self.window.stack.currentWidget(), self.window.table_page)
        self.window.table_page.back.emit()
        self.assertIs(self.window.stack.currentWidget(), self.window.start_page)
        for mode in (C.MODE_COMPRESS, C.MODE_CONVERT, C.MODE_BOTH, C.MODE_TERMIN):
            self.window.open_mode(mode)
        self.window.open_mode(C.MODE_MASSEFFECT_CALC)
        self.assertEqual(self.window.title_bar._title, f"{C.APP_NAME} · CALCULATOR")

    def test_calc_inputs_buttons_chain_copy_remove_clear(self):
        page = self.window.calc_page
        first = page.steps[0]
        first.a.setPlainText("100")
        first.b.setPlainText("7")
        first.op.setCurrentIndex(3)
        page.btn_recalc.click()
        self.assertIn("QUOTIENT: 14", first.output.toPlainText())
        page.btn_add.click()
        second = page.steps[1]
        self.assertTrue(second.a.isReadOnly())
        self.assertEqual(second.a.toPlainText(), "14")
        second.b.setPlainText("5")
        page.recalculate()
        self.assertEqual(second.output.toPlainText(), "19")
        second.btn_copy.click()
        self.assertEqual(self.app.clipboard().text(), "19")
        first.btn_remove.click()
        self.assertEqual(len(page.steps), 1)
        self.assertFalse(page.steps[0].a.isReadOnly())
        page.btn_clear.click()
        self.assertEqual(len(page.steps), 1)
        self.assertEqual(page.steps[0].output.toPlainText(), "")

    def test_table_model_columns_pager_search_jump_accordion(self):
        page = self.window.table_page
        data = TableData(["Name", "Zahl"], [[f"Person-{i}", str(i)] for i in range(251)], "Semikolon")
        page.install_data(data, "daten.csv")
        self.assertEqual(page.model.rowCount(), 100)
        self.assertEqual(page.model.pages, 3)
        self.assertEqual(page.model.data(page.model.index(0, 0)), "Person-0")
        page.btn_next.click()
        self.assertEqual(page.model.data(page.model.index(0, 0)), "Person-100")
        page.btn_last.click()
        self.assertEqual(page.model.page, 3)
        page.btn_prev.click()
        self.assertEqual(page.model.page, 2)
        with patch("letz_fetz.gui.masseffect_pages.random.randint", return_value=1):
            page.btn_rand.click()
        self.assertEqual(page.model.page, 1)
        page.goto_input.setText("3")
        page.btn_go.click()
        self.assertEqual(page.model.rowCount(), 51)
        page.btn_first.click()
        self.assertEqual(page.model.page, 1)
        page.btn_top.click()
        page.btn_bottom.click()
        checkbox = page.columns_host.findChildren(QCheckBox)[1]
        checkbox.setChecked(False)
        self.assertTrue(page.table.isColumnHidden(1))
        checkbox.setChecked(True)
        self.assertFalse(page.table.isColumnHidden(1))
        page.accordion.click()
        self.assertFalse(page.columns_scroll.isVisibleTo(page))
        page.accordion.click()
        with patch.object(_HitDialog, "exec", return_value=1):
            page.search_input.setText("Person-201")
            page.btn_search.click()
        self.assertEqual(page.model.page, 3)
        self.assertEqual(page.table.selectionModel().selectedRows()[0].row(), 1)
        page.per_page.setCurrentIndex(0)
        self.assertEqual(page.model.per_page, 25)
        self.assertEqual(page.model.page, 1)

    def test_async_csv_load(self):
        page = self.window.table_page
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            path.write_text("Name;Zahl\nAlice;5\nBob;6\n", encoding="utf-8")
            with patch("letz_fetz.gui.masseffect_pages.QFileDialog.getOpenFileName",
                       return_value=(str(path), "Tabellen (*.csv *.txt)")):
                page.btn_file.click()
            from PySide6.QtTest import QTest
            for _ in range(80):
                self.app.processEvents()
                if page.model.rowCount() == 2 and page._loader is None:
                    break
                QTest.qWait(20)
            self.assertEqual(page.filename, "test.csv")
            self.assertEqual(page.model.rows, [["Alice", "5"], ["Bob", "6"]])


if __name__ == "__main__":
    unittest.main()
