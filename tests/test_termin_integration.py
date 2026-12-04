"""Integrationstests: Terminlogik und Qt-Startansicht von LETZ_FETZ."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import Future

from TerminTool import termin_tool as T

# Qt-Tests sind unter Windows mit installiertem PySide6 regulär ausführbar.
# In CI-Umgebungen ohne Display wird auf die Qt-Offscreen-Plattform gewechselt.
if sys.platform != "win32" and not os.environ.get("DISPLAY"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtWidgets import QApplication
    from letz_fetz.gui.theme import init_theme
    from letz_fetz.gui.main_window import MainWindow
    from letz_fetz.gui.termin_page import CalendarPicker, ReminderPicker, TimePicker
    HAS_QT = True
except ImportError:
    HAS_QT = False


class TerminCoreIntegrationTests(unittest.TestCase):
    def test_existing_termin_format_and_save_roundtrip(self):
        saved = [T.Appointment("", "Projekt", "12.10.2026", "11:00", [], "Test", 5)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Termine.txt"
            T.save_appointments(saved, path)
            result = T.load_appointments(path)
            self.assertEqual(result[0].full_title, "📆 Projekt")
            self.assertEqual(result[0].effective_reminders, ["30 Minuten vorher (automatisch)"])
            self.assertEqual(result[0].duration_minutes, 5)

    def test_source_tool_files_present(self):
        base = Path(T.__file__).parent
        for filename in ("Termine.txt", "termin_tool.py", "README.txt", "test_termin_tool.py"):
            self.assertTrue((base / filename).is_file(), filename)


class BoundedQueueTests(unittest.TestCase):
    def test_many_batch_jobs_keep_queue_bounded(self):
        """Nur Worker × 2 offene Futures, auch bei vielen Eingaben."""
        from letz_fetz import batch

        pools = []

        class FakeFuture(Future):
            def __init__(self, pool, job):
                super().__init__()
                self.pool = pool
                self.set_result({"src": job["src"], "ok": True})

            def result(self, timeout=None):
                self.pool.outstanding -= 1
                return super().result(timeout)

        class FakePool:
            def __init__(self, max_workers, **kwargs):
                self.outstanding = 0
                self.max_outstanding = 0
                pools.append(self)

            def submit(self, fn, job):
                self.outstanding += 1
                self.max_outstanding = max(self.max_outstanding, self.outstanding)
                return FakeFuture(self, job)

            def shutdown(self, **kwargs):
                pass

        jobs = [{"src": f"f{i}.png", "dst": f"out{i}.png"} for i in range(300)]
        results = []
        with patch.object(batch, "ProcessPoolExecutor", FakePool):
            self.assertTrue(batch.run_batch(jobs, 3, results.append))
        self.assertEqual(len(results), len(jobs))
        self.assertLessEqual(pools[0].max_outstanding, 6)


@unittest.skipUnless(HAS_QT, "PySide6 nicht installiert (Qt-Funktionstest unter Windows ausführen)")
class QtIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        init_theme(cls.app)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patch_path = patch.object(T, "output_path", return_value=Path(self.tmp.name) / "Termine.txt")
        self.patch_path.start()
        self.window = MainWindow()
        self.page = self.window.termin_page

    def tearDown(self):
        self.window.close()
        self.patch_path.stop()
        self.tmp.cleanup()

    def test_seven_start_buttons_and_three_existing_modes(self):
        self.assertEqual(len(self.window.start_page.tiles), 7)
        self.assertEqual([tile.text() for tile in self.window.start_page.tiles], [
            "BILDKOMPRIMIERUNG", "BILDKONVERTER", "KOMPRIMIERUNG & KONVERTER", "TERMIN-TOOL",
            "CALCULATOR", "TABLEVIEWER", "PROMPT GENERATOR",
        ])
        from letz_fetz import config as C
        for mode in (C.MODE_COMPRESS, C.MODE_CONVERT, C.MODE_BOTH):
            self.window.open_mode(mode)
            self.assertIs(self.window.stack.currentWidget(), self.window.work_page)
        self.window.open_mode(C.MODE_TERMIN)
        self.assertIs(self.window.stack.currentWidget(), self.page)
        self.page.back.emit()
        self.assertIs(self.window.stack.currentWidget(), self.window.start_page)

    def test_form_add_update_delete_save_reload(self):
        self.window.open_mode("termin")
        self.page.emoji.setText("⭐")
        self.page.title.setText("Abnahme")
        self.page.date.setText("12.10.2026")
        self.page.time.setText("11:30")
        self.page.duration.setCurrentText("75")
        self.page.reminders[0].setCurrentText("1 Tag vorher")
        self.page.description.setPlainText("Zeile 1\nZeile 2")
        self.page.btn_add.click()
        self.assertEqual(len(self.page.appointments), 1)
        self.assertEqual(self.page.table.item(0, 2).text(), "75 Min.")
        self.assertEqual(self.page.duration.currentText(), "5")
        self.page.table.selectRow(0)
        self.assertEqual(self.page.duration.currentText(), "75")
        self.page.duration.setCurrentText("90")
        self.page.btn_update.click()
        self.assertEqual(self.page.appointments[0].duration_minutes, 90)
        with patch.object(self.page, "_info"):
            self.page.btn_save.click()
        result = T.load_appointments()
        self.assertEqual(result[0].duration_minutes, 90)
        self.assertEqual(result[0].description, "Zeile 1\nZeile 2")
        with patch.object(self.page, "_confirm", return_value=True):
            self.page.btn_delete.click()
        self.assertEqual(self.page.table.rowCount(), 0)
        self.assertEqual(len(self.page.appointments), 0)

    def test_date_time_and_reminder_pickers(self):
        calendar_picker = CalendarPicker(self.page, "12.10.2026")
        calendar_picker._today()
        self.assertEqual(calendar_picker.value, __import__("datetime").date.today().strftime(T.DATE_FORMAT))
        calendar_picker.close()
        picker = TimePicker(self.page, "11:55")
        picker._accept()
        self.assertEqual(picker.value, "11:55")
        picker.close()
        reminder = ReminderPicker(self.page, "1 Tag vorher")
        reminder._accept()
        self.assertEqual(reminder.value, "1 Tag vorher")
        reminder.close()


if __name__ == "__main__":
    unittest.main()
