import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest.mock import patch

from termin_tool import (
    DEFAULT_DURATION_MINUTES,
    DEFAULT_EMOJI,
    HEADER_TEXT,
    Appointment,
    AppointmentApp,
    load_appointments,
    normalize_date,
    normalize_duration,
    normalize_time,
    parse_appointments,
    save_appointments,
    serialize_appointments,
    validate_appointment,
)


class TerminToolTests(unittest.TestCase):
    def test_date_normalization(self):
        self.assertEqual(normalize_date("6.10.2026"), "06.10.2026")
        with self.assertRaises(ValueError):
            normalize_date("31.02.2026")

    def test_time_normalization(self):
        self.assertEqual(normalize_time("9:05"), "09:05")
        with self.assertRaises(ValueError):
            normalize_time("24:00")

    def test_default_emoji_and_reminder(self):
        appointment = Appointment("", "Test", "06.10.2026", "10:15", [], "Beschreibung")
        text = serialize_appointments([appointment])
        self.assertIn(f"Titel: {DEFAULT_EMOJI} Test", text)
        self.assertIn("Termindauer: 5 Minuten", text)
        self.assertIn("Erinnerung 1: 30 Minuten vorher (automatisch)", text)
        self.assertTrue(text.startswith(HEADER_TEXT))

    def test_duration_manual_numeric_input_and_limits(self):
        for value, result in ((" 5 ", 5), ("1", 1), ("90", 90), ("10080", 10080), (240, 240)):
            with self.subTest(value=value):
                self.assertEqual(normalize_duration(value), result)
        for invalid in ("", "0", "-5", "2.5", "fünf", "5 Minuten", "10081", "1e3", True):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    normalize_duration(invalid)

    def test_duration_roundtrip_and_singular_minute(self):
        for value in (1, 5, 15, 90, 10080):
            with self.subTest(duration=value):
                appointment = Appointment("", "Dauer", "06.10.2026", "10:15", [], "", value)
                text = serialize_appointments([appointment])
                unit = "Minute" if value == 1 else "Minuten"
                self.assertIn(f"Termindauer: {value} {unit}", text)
                parsed = parse_appointments(text)
                self.assertEqual(parsed[0].duration_minutes, value)

    def test_legacy_output_without_duration_is_compatible(self):
        appointment = Appointment("", "Alttermin", "06.10.2026", "10:15", [], "Termindauer: 99 Minuten")
        modern = serialize_appointments([appointment])
        legacy = modern.replace("Termindauer: 5 Minuten\n", "", 1)
        parsed = parse_appointments(legacy)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].duration_minutes, DEFAULT_DURATION_MINUTES)
        self.assertEqual(parsed[0].description, "Termindauer: 99 Minuten")

    def test_invalid_duration_in_existing_output_rejected(self):
        text = serialize_appointments([Appointment("", "Test", "06.10.2026", "10:15")])
        for bad in ("0 Minuten", "fünf Minuten", "10081 Minuten", "10 Stunden"):
            with self.subTest(value=bad):
                self.assertEqual(parse_appointments(text.replace("5 Minuten\n", bad + "\n", 1)), [])

    def test_duration_validation_in_appointment(self):
        appointment = Appointment("", "Test", "06.10.2026", "10:15", duration_minutes=" 45 ")
        self.assertEqual(validate_appointment(appointment).duration_minutes, 45)
        appointment.duration_minutes = "0"
        with self.assertRaises(ValueError):
            validate_appointment(appointment)

    def test_five_reminders(self):
        reminders = [f"{value} Minuten vorher" for value in (5, 10, 15, 30, 45)]
        appointment = Appointment("🔔", "Mehrfach", "06.10.2026", "11:00", reminders, "")
        text = serialize_appointments([appointment])
        for index, reminder in enumerate(reminders, start=1):
            self.assertIn(f"Erinnerung {index}: {reminder}", text)

    def test_roundtrip(self):
        appointment = Appointment("🚗", "Service", "07.10.2026", "08:30", ["1 Tag vorher"], "Zeile 1\nZeile 2")
        text = serialize_appointments([appointment])
        parsed = parse_appointments(text)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].emoji, "🚗")
        self.assertEqual(parsed[0].title, "Service")
        self.assertEqual(parsed[0].description, "Zeile 1\nZeile 2")

    def test_hundred_appointments_limit(self):
        items = [Appointment("", f"Termin {i}", "06.10.2026", "10:00", [], "") for i in range(100)]
        text = serialize_appointments(items)
        self.assertEqual(text.count("===== Ende Termin ====="), 100)
        with self.assertRaises(ValueError):
            serialize_appointments(items + [Appointment("", "101", "06.10.2026", "10:00", [], "")])

    def test_utf8_file_save_and_load(self):
        appointment = Appointment("📌", "Ärztetermin", "08.10.2026", "14:05", [], "Emoji ✅", 75)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "Termine.txt"
            save_appointments([appointment], target)
            raw = target.read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
            loaded = load_appointments(target)
            self.assertEqual(loaded[0].full_title, "📌 Ärztetermin")
            self.assertEqual(loaded[0].duration_minutes, 75)


class TerminToolGUITests(unittest.TestCase):
    def setUp(self):
        with patch("termin_tool.load_appointments", return_value=[]):
            try:
                self.app = AppointmentApp()
            except tk.TclError as exc:
                self.skipTest(f"Keine GUI-Anzeige verfügbar: {exc}")
        self.app.withdraw()

    def tearDown(self):
        if hasattr(self, "app"):
            self.app.destroy()

    def test_duration_dropdown_add_select_update_and_clear(self):
        # Tkinter nests the duration combo inside its form pane.
        def descendants(widget):
            for child in widget.winfo_children():
                yield child
                yield from descendants(child)

        combos = [child for child in descendants(self.app) if isinstance(child, ttk.Combobox)]
        self.assertTrue(any(str(combo.cget("state")) == "normal" and "5" in combo.cget("values") for combo in combos))
        self.assertEqual(self.app.duration_var.get(), "5")
        self.assertIn("duration", self.app.tree["columns"])

        self.app.title_var.set("GUI-Termintest")
        self.app.date_var.set("06.10.2026")
        self.app.time_var.set("09:15")
        self.app.duration_var.set("45")
        self.app._add_appointment()
        self.assertEqual(self.app.appointments[0].duration_minutes, 45)
        self.assertEqual(self.app.tree.item(self.app.tree.get_children()[0], "values")[2], "45 Min.")
        self.assertEqual(self.app.duration_var.get(), "5")

        self.app.tree.selection_set(self.app.tree.get_children()[0])
        self.app._on_tree_select()
        self.assertEqual(self.app.duration_var.get(), "45")
        self.app.duration_var.set("120")
        self.app._update_selected()
        self.assertEqual(self.app.appointments[0].duration_minutes, 120)
        self.assertEqual(self.app.tree.item(self.app.tree.get_children()[0], "values")[2], "120 Min.")

        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "Termine.txt"
            with patch("termin_tool.output_path", return_value=destination), patch("termin_tool.messagebox.showinfo"):
                self.app._save()
            self.assertEqual(load_appointments(destination)[0].duration_minutes, 120)

        with patch("termin_tool.messagebox.askyesno", return_value=True):
            self.app._delete_selected()
        self.assertFalse(self.app.appointments)
        self.assertFalse(self.app.tree.get_children())
        self.assertEqual(self.app.duration_var.get(), "5")

    def test_invalid_duration_blocks_new_appointment(self):
        self.app.title_var.set("Ungültig")
        self.app.duration_var.set("0")
        with patch("termin_tool.messagebox.showerror") as error:
            self.app._add_appointment()
        self.assertTrue(error.called)
        self.assertEqual(len(self.app.appointments), 0)
        self.assertEqual(len(self.app.tree.get_children()), 0)


if __name__ == "__main__":
    unittest.main()
