from __future__ import annotations

import calendar
import os
import re
import tempfile
import tkinter as tk
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Callable, List, Optional, Tuple, Union

APP_TITLE = "Termin-Tool für Chatwiedergabe"
MAX_APPOINTMENTS = 100
MAX_REMINDERS = 5
DEFAULT_DURATION_MINUTES = 5
MAX_DURATION_MINUTES = 10080
DURATION_PRESETS = ("1", "5", "10", "15", "20", "30", "45", "60", "90", "120", "180", "240")
DEFAULT_EMOJI = "📆"
GERMAN_MONTHS = ("", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember")
OUTPUT_FILENAME = "Termine.txt"
DATE_FORMAT = "%d.%m.%Y"
TIME_FORMAT = "%H:%M"

HEADER_TEXT = (
    "Folgende Termine sind in meinem Terminkalender entsprechend einzutragen, die Regeln sind wie folgt:\n"
    "+ Titel ist immer: Emoji + Terminname\n"
    "+ Die Termindauer ist in Minuten angegeben und beträgt ohne Änderung 5 Minuten.\n"
    "+ Wurde keine Erinnerung hinzugefügt, dann ist automatisch immer eine Erinnerung 30 Minuten vor dem Termin eine Erinnerung strickt hinzuzufügen."
)

START_MARKER = "===== Termin {number:03d} ====="
END_MARKER = "===== Ende Termin ====="


@dataclass
class Appointment:
    emoji: str
    title: str
    date_text: str
    time_text: str
    reminders: List[str] = field(default_factory=list)
    description: str = ""
    duration_minutes: int = DEFAULT_DURATION_MINUTES

    @property
    def effective_emoji(self) -> str:
        return self.emoji.strip() or DEFAULT_EMOJI

    @property
    def full_title(self) -> str:
        return f"{self.effective_emoji} {self.title.strip()}"

    @property
    def effective_reminders(self) -> List[str]:
        cleaned = [item.strip() for item in self.reminders if item.strip()]
        return cleaned if cleaned else ["30 Minuten vorher (automatisch)"]


def app_directory() -> Path:
    """Return the directory containing the executable/script, never the current working directory."""
    return Path(__file__).resolve().parent


def desktop_directory() -> Path:
    """Tatsächlicher Desktop des angemeldeten Benutzers (auch umgeleitet)."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        from uuid import UUID

        folder_id = (ctypes.c_ubyte * 16).from_buffer_copy(
            UUID("B4BFCC3A-DB2C-424C-B029-7FE99A87C641").bytes_le)
        path = ctypes.c_void_p()
        get_path = ctypes.windll.shell32.SHGetKnownFolderPath
        get_path.argtypes = (ctypes.c_void_p, wintypes.DWORD, wintypes.HANDLE, ctypes.POINTER(ctypes.c_void_p))
        get_path.restype = ctypes.c_long
        free = ctypes.windll.ole32.CoTaskMemFree
        free.argtypes = (ctypes.c_void_p,)
        free.restype = None
        try:
            result = get_path(ctypes.byref(folder_id), 0, None, ctypes.byref(path))
            if result != 0 or not path.value:
                raise OSError(f"Windows-Desktop konnte nicht ermittelt werden (HRESULT 0x{result & 0xFFFFFFFF:08X}).")
            return Path(ctypes.wstring_at(path))
        finally:
            if path.value:
                free(path)
    return Path.home() / "Desktop"


def output_path() -> Path:
    return desktop_directory() / OUTPUT_FILENAME


def normalize_date(value: str) -> str:
    value = value.strip()
    parts = value.split(".")
    if len(parts) != 3:
        raise ValueError("Datum muss im Format TT.MM.JJJJ eingegeben werden.")
    try:
        day, month, year = (int(part) for part in parts)
        parsed = date(year, month, day)
    except (TypeError, ValueError) as exc:
        raise ValueError("Ungültiges Datum. Erwartet wird TT.MM.JJJJ.") from exc
    return parsed.strftime(DATE_FORMAT)


def normalize_time(value: str) -> str:
    value = value.strip()
    match = re.fullmatch(r"(\d{1,2}):(\d{2})", value)
    if not match:
        raise ValueError("Uhrzeit muss im Format HH:MM eingegeben werden.")
    hour, minute = map(int, match.groups())
    if hour > 23 or minute > 59:
        raise ValueError("Ungültige Uhrzeit. Erwartet wird HH:MM von 00:00 bis 23:59.")
    return f"{hour:02d}:{minute:02d}"


def normalize_duration(value: Union[str, int]) -> int:
    """Validate an editable duration in whole minutes; do not silently round it."""
    if isinstance(value, bool) or not re.fullmatch(r"[0-9]+", str(value).strip()):
        raise ValueError("Termindauer muss als ganze Zahl in Minuten eingegeben werden.")
    duration = int(str(value).strip())
    if not 1 <= duration <= MAX_DURATION_MINUTES:
        raise ValueError(f"Termindauer muss zwischen 1 und {MAX_DURATION_MINUTES} Minuten liegen.")
    return duration


def validate_appointment(appointment: Appointment) -> Appointment:
    title = appointment.title.strip()
    if not title:
        raise ValueError("Bitte einen Termintitel eingeben.")

    normalized_date = normalize_date(appointment.date_text)
    normalized_time = normalize_time(appointment.time_text)
    normalized_duration = normalize_duration(appointment.duration_minutes)
    reminders = [item.strip() for item in appointment.reminders if item.strip()]

    if len(reminders) > MAX_REMINDERS:
        raise ValueError(f"Es sind maximal {MAX_REMINDERS} Erinnerungen erlaubt.")

    if any("\n" in reminder or "\r" in reminder for reminder in reminders):
        raise ValueError("Erinnerungen dürfen keine Zeilenumbrüche enthalten.")

    return Appointment(
        emoji=appointment.emoji.strip() or DEFAULT_EMOJI,
        title=title,
        date_text=normalized_date,
        time_text=normalized_time,
        reminders=reminders,
        description=appointment.description.rstrip(),
        duration_minutes=normalized_duration,
    )


def serialize_appointments(appointments: List[Appointment]) -> str:
    if len(appointments) > MAX_APPOINTMENTS:
        raise ValueError(f"Es können maximal {MAX_APPOINTMENTS} Termine gespeichert werden.")

    lines: List[str] = [HEADER_TEXT, ""]
    for number, raw_appointment in enumerate(appointments, start=1):
        appointment = validate_appointment(raw_appointment)
        lines.append(START_MARKER.format(number=number))
        lines.append(f"Titel: {appointment.full_title}")
        lines.append(f"Datum: {appointment.date_text}")
        lines.append(f"Uhrzeit: {appointment.time_text}")
        unit = "Minute" if appointment.duration_minutes == 1 else "Minuten"
        lines.append(f"Termindauer: {appointment.duration_minutes} {unit}")
        for reminder_number, reminder in enumerate(appointment.effective_reminders, start=1):
            lines.append(f"Erinnerung {reminder_number}: {reminder}")
        lines.append("Beschreibung:")
        if appointment.description:
            lines.extend(appointment.description.splitlines())
        else:
            lines.append("-")
        lines.append(END_MARKER)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def save_appointments(appointments: List[Appointment], destination: Optional[Path] = None) -> Path:
    destination = destination or output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    content = serialize_appointments(appointments)

    # Atomic replace avoids a half-written Termine.txt if saving is interrupted.
    handle, temp_name = tempfile.mkstemp(
        prefix=f".{destination.stem}_",
        suffix=".tmp",
        dir=destination.parent,
        text=False,
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(handle, "wb") as temp_file:
            temp_file.write(content.encode("utf-8-sig"))
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_path, destination)
    except Exception:
        try:
            temp_path.unlink(missing_ok=True)
        finally:
            raise

    return destination


def parse_appointments(text: str) -> List[Appointment]:
    """Parse files written by this tool. Unknown/free text outside appointment blocks is ignored."""
    text = text.lstrip("\ufeff")
    block_pattern = re.compile(
        r"^===== Termin \d{3} =====\s*$\n(.*?)^===== Ende Termin =====\s*$",
        re.MULTILINE | re.DOTALL,
    )
    appointments: List[Appointment] = []

    for block in block_pattern.findall(text):
        lines = block.splitlines()
        try:
            description_start = lines.index("Beschreibung:")
        except ValueError:
            description_start = len(lines)
        fields = lines[:description_start]
        title_line = next((line for line in fields if line.startswith("Titel: ")), "")
        date_line = next((line for line in fields if line.startswith("Datum: ")), "")
        time_line = next((line for line in fields if line.startswith("Uhrzeit: ")), "")
        duration_line = next((line for line in fields if line.startswith("Termindauer: ")), None)

        if not (title_line and date_line and time_line):
            continue

        full_title = title_line[len("Titel: "):].strip()
        if " " in full_title:
            emoji, title = full_title.split(" ", 1)
        else:
            emoji, title = DEFAULT_EMOJI, full_title

        reminders = []
        for line in fields:
            if re.match(r"^Erinnerung \d+: ", line):
                reminder = line.split(": ", 1)[1].strip()
                if reminder and reminder != "30 Minuten vorher (automatisch)":
                    reminders.append(reminder)

        description = ""
        try:
            desc_index = lines.index("Beschreibung:")
            desc_lines = lines[desc_index + 1 :]
            if desc_lines == ["-"]:
                desc_lines = []
            description = "\n".join(desc_lines).rstrip()
        except ValueError:
            pass

        try:
            # Old Termine.txt files have no duration and therefore use the default.
            duration = DEFAULT_DURATION_MINUTES
            if duration_line is not None:
                match = re.fullmatch(r"([0-9]+) (?:Minute|Minuten)", duration_line[len("Termindauer: "):].strip())
                if match is None:
                    continue
                duration = normalize_duration(match.group(1))
            appointment = validate_appointment(
                Appointment(
                    emoji=emoji,
                    title=title,
                    date_text=date_line[len("Datum: "):].strip(),
                    time_text=time_line[len("Uhrzeit: "):].strip(),
                    reminders=reminders[:MAX_REMINDERS],
                    description=description,
                    duration_minutes=duration,
                )
            )
        except ValueError:
            continue

        appointments.append(appointment)
        if len(appointments) >= MAX_APPOINTMENTS:
            break

    return appointments


def load_appointments(source: Optional[Path] = None) -> List[Appointment]:
    if source is None:
        source = output_path()
        # Bestehende Termine beim ersten Wechsel erhalten; nie in die alte
        # Projektdatei zurückschreiben. Eine vorhandene Desktop-Datei hat Vorrang.
        if not source.exists():
            source = app_directory() / OUTPUT_FILENAME
    if not source.exists():
        return []
    return parse_appointments(source.read_text(encoding="utf-8-sig"))


class CalendarDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc, initial: str, on_select: Callable[[str], None]):
        super().__init__(parent)
        self.title("Datum auswählen")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_select = on_select

        try:
            selected = datetime.strptime(normalize_date(initial), DATE_FORMAT).date()
        except ValueError:
            selected = date.today()

        self.year = selected.year
        self.month = selected.month
        self.selected_day = selected.day

        self.columnconfigure(0, weight=1)
        self.calendar_frame = ttk.Frame(self, padding=12)
        self.calendar_frame.grid(sticky="nsew")
        self._build_calendar()
        self.bind("<Escape>", lambda _event: self.destroy())

    def _change_month(self, delta: int) -> None:
        month = self.month + delta
        year = self.year
        if month < 1:
            month = 12
            year -= 1
        elif month > 12:
            month = 1
            year += 1
        self.month, self.year = month, year
        self._build_calendar()

    def _build_calendar(self) -> None:
        for child in self.calendar_frame.winfo_children():
            child.destroy()

        nav = ttk.Frame(self.calendar_frame)
        nav.grid(row=0, column=0, columnspan=7, sticky="ew", pady=(0, 8))
        ttk.Button(nav, text="◀", width=4, command=lambda: self._change_month(-1)).pack(side="left")
        ttk.Label(
            nav,
            text=f"{GERMAN_MONTHS[self.month]} {self.year}",
            anchor="center",
            font=("Segoe UI", 11, "bold"),
            width=22,
        ).pack(side="left", padx=8)
        ttk.Button(nav, text="▶", width=4, command=lambda: self._change_month(1)).pack(side="left")

        weekdays = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
        for column, weekday in enumerate(weekdays):
            ttk.Label(self.calendar_frame, text=weekday, anchor="center", width=5).grid(
                row=1, column=column, padx=2, pady=2
            )

        cal = calendar.Calendar(firstweekday=calendar.MONDAY)
        for row_index, week in enumerate(cal.monthdayscalendar(self.year, self.month), start=2):
            for column, day_value in enumerate(week):
                if day_value == 0:
                    ttk.Label(self.calendar_frame, text="", width=5).grid(
                        row=row_index, column=column, padx=2, pady=2
                    )
                    continue
                ttk.Button(
                    self.calendar_frame,
                    text=str(day_value),
                    width=5,
                    command=lambda day=day_value: self._select(day),
                ).grid(row=row_index, column=column, padx=2, pady=2)

        ttk.Button(self.calendar_frame, text="Heute", command=self._select_today).grid(
            row=9, column=0, columnspan=7, sticky="ew", pady=(8, 0)
        )

    def _select_today(self) -> None:
        today = date.today()
        self.on_select(today.strftime(DATE_FORMAT))
        self.destroy()

    def _select(self, day_value: int) -> None:
        selected = date(self.year, self.month, day_value)
        self.on_select(selected.strftime(DATE_FORMAT))
        self.destroy()


class TimeDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc, initial: str, on_select: Callable[[str], None]):
        super().__init__(parent)
        self.title("Uhrzeit auswählen")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_select = on_select

        try:
            normalized = normalize_time(initial)
            hour, minute = normalized.split(":")
        except ValueError:
            now = datetime.now()
            hour, minute = f"{now.hour:02d}", f"{now.minute:02d}"

        frame = ttk.Frame(self, padding=16)
        frame.grid()
        ttk.Label(frame, text="Stunde").grid(row=0, column=0, padx=6, pady=(0, 4))
        ttk.Label(frame, text="Minute").grid(row=0, column=1, padx=6, pady=(0, 4))

        self.hour_var = tk.StringVar(value=hour)
        self.minute_var = tk.StringVar(value=minute)
        hour_spin = ttk.Spinbox(frame, from_=0, to=23, width=6, textvariable=self.hour_var, format="%02.0f")
        minute_spin = ttk.Spinbox(frame, from_=0, to=59, width=6, textvariable=self.minute_var, format="%02.0f")
        hour_spin.grid(row=1, column=0, padx=6)
        minute_spin.grid(row=1, column=1, padx=6)

        ttk.Button(frame, text="Übernehmen", command=self._accept).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0)
        )
        self.bind("<Return>", lambda _event: self._accept())
        self.bind("<Escape>", lambda _event: self.destroy())

    def _accept(self) -> None:
        try:
            value = normalize_time(f"{int(self.hour_var.get()):02d}:{int(self.minute_var.get()):02d}")
        except (ValueError, TypeError):
            messagebox.showerror("Ungültige Uhrzeit", "Bitte eine gültige Stunde und Minute auswählen.", parent=self)
            return
        self.on_select(value)
        self.destroy()


class ReminderDialog(tk.Toplevel):
    UNITS = ["Minuten", "Stunden", "Tage", "Wochen"]

    def __init__(self, parent: tk.Misc, initial: str, on_select: Callable[[str], None]):
        super().__init__(parent)
        self.title("Erinnerung auswählen")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_select = on_select

        frame = ttk.Frame(self, padding=16)
        frame.grid()
        ttk.Label(frame, text="Zeitspanne vor dem Termin").grid(row=0, column=0, columnspan=2, sticky="w")

        amount, unit = self._parse_initial(initial)
        self.amount_var = tk.StringVar(value=amount)
        self.unit_var = tk.StringVar(value=unit)

        ttk.Spinbox(frame, from_=1, to=999, width=8, textvariable=self.amount_var).grid(
            row=1, column=0, padx=(0, 8), pady=8
        )
        ttk.Combobox(frame, state="readonly", values=self.UNITS, width=12, textvariable=self.unit_var).grid(
            row=1, column=1, pady=8
        )

        button_frame = ttk.Frame(frame)
        button_frame.grid(row=2, column=0, columnspan=2, sticky="ew")
        ttk.Button(button_frame, text="Übernehmen", command=self._accept).pack(side="left", expand=True, fill="x")
        ttk.Button(button_frame, text="Leeren", command=self._clear).pack(side="left", expand=True, fill="x", padx=(8, 0))
        self.bind("<Return>", lambda _event: self._accept())
        self.bind("<Escape>", lambda _event: self.destroy())

    @classmethod
    def _parse_initial(cls, value: str) -> Tuple[str, str]:
        match = re.fullmatch(r"\s*(\d+)\s+(Minute|Minuten|Stunde|Stunden|Tag|Tage|Woche|Wochen)\s+vorher\s*", value)
        if match:
            unit = {
                "Minute": "Minuten",
                "Minuten": "Minuten",
                "Stunde": "Stunden",
                "Stunden": "Stunden",
                "Tag": "Tage",
                "Tage": "Tage",
                "Woche": "Wochen",
                "Wochen": "Wochen",
            }[match.group(2)]
            return match.group(1), unit
        return "30", "Minuten"

    def _accept(self) -> None:
        try:
            amount = int(self.amount_var.get())
            if amount < 1 or amount > 999:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ungültige Erinnerung", "Bitte eine Zahl von 1 bis 999 eingeben.", parent=self)
            return

        unit = self.unit_var.get() if self.unit_var.get() in self.UNITS else "Minuten"
        if amount == 1:
            unit = {"Minuten": "Minute", "Stunden": "Stunde", "Tage": "Tag", "Wochen": "Woche"}[unit]
        self.on_select(f"{amount} {unit} vorher")
        self.destroy()

    def _clear(self) -> None:
        self.on_select("")
        self.destroy()


class AppointmentApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1120x780")
        self.minsize(980, 680)
        self.option_add("*Font", ("Segoe UI", 10))

        self.appointments: List[Appointment] = []
        self.selected_index: Optional[int] = None

        self.emoji_var = tk.StringVar()
        self.title_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().strftime(DATE_FORMAT))
        self.time_var = tk.StringVar(value=datetime.now().strftime(TIME_FORMAT))
        self.duration_var = tk.StringVar(value=str(DEFAULT_DURATION_MINUTES))
        self.reminder_vars = [tk.StringVar() for _ in range(MAX_REMINDERS)]
        self.status_var = tk.StringVar(value="Bereit.")

        self._configure_styles()
        self._build_ui()
        self._load_existing_file()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(10, 7))
        style.configure("TButton", padding=(8, 5))
        style.configure("Treeview", rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=(16, 14, 16, 6))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text=APP_TITLE, font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Maximal 100 Termine · bis zu 5 Erinnerungen je Termin · Speicherung als UTF-8 in Termine.txt auf dem Desktop",
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))

        content = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        content.grid(row=1, column=0, sticky="nsew", padx=16, pady=8)

        form_container = ttk.Frame(content, padding=12)
        list_container = ttk.Frame(content, padding=12)
        content.add(form_container, weight=1)
        content.add(list_container, weight=2)

        form_container.columnconfigure(1, weight=1)

        row = 0
        ttk.Label(form_container, text="Emoji (optional)").grid(row=row, column=0, sticky="w", pady=5)
        emoji_entry = ttk.Entry(form_container, textvariable=self.emoji_var, width=12, font=("Segoe UI Emoji", 12))
        emoji_entry.grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Label(form_container, text=f"leer = {DEFAULT_EMOJI}", font=("Segoe UI", 9)).grid(row=row, column=2, sticky="w", padx=(8, 0))

        row += 1
        ttk.Label(form_container, text="Termintitel *").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(form_container, textvariable=self.title_var).grid(row=row, column=1, columnspan=2, sticky="ew", pady=5)

        row += 1
        ttk.Label(form_container, text="Datum *").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(form_container, textvariable=self.date_var).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Button(form_container, text="Kalender…", command=self._open_calendar).grid(row=row, column=2, padx=(8, 0), pady=5)

        row += 1
        ttk.Label(form_container, text="Uhrzeit *").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(form_container, textvariable=self.time_var).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Button(form_container, text="Uhrzeit…", command=self._open_time_picker).grid(row=row, column=2, padx=(8, 0), pady=5)

        row += 1
        ttk.Label(form_container, text="Termindauer (Min.) *").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Combobox(
            form_container,
            textvariable=self.duration_var,
            values=DURATION_PRESETS,
            state="normal",  # Editable: select a preset or type any valid whole-minute value.
        ).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Label(form_container, text="Standard: 5", font=("Segoe UI", 9)).grid(
            row=row, column=2, sticky="w", padx=(8, 0)
        )

        row += 1
        ttk.Separator(form_container).grid(row=row, column=0, columnspan=3, sticky="ew", pady=10)

        row += 1
        ttk.Label(form_container, text="Erinnerungen (optional, maximal 5)", font=("Segoe UI", 10, "bold")).grid(
            row=row, column=0, columnspan=3, sticky="w", pady=(0, 3)
        )
        ttk.Label(
            form_container,
            text="Ohne Eintrag wird beim Speichern automatisch „30 Minuten vorher“ gesetzt.",
            font=("Segoe UI", 9),
        ).grid(row=row + 1, column=0, columnspan=3, sticky="w", pady=(0, 5))
        row += 2

        reminder_presets = [
            "",
            "5 Minuten vorher",
            "10 Minuten vorher",
            "15 Minuten vorher",
            "30 Minuten vorher",
            "1 Stunde vorher",
            "2 Stunden vorher",
            "1 Tag vorher",
            "2 Tage vorher",
            "1 Woche vorher",
        ]
        for index, variable in enumerate(self.reminder_vars, start=1):
            ttk.Label(form_container, text=f"Erinnerung {index}").grid(row=row, column=0, sticky="w", pady=3)
            combo = ttk.Combobox(form_container, textvariable=variable, values=reminder_presets)
            combo.grid(row=row, column=1, sticky="ew", pady=3)
            ttk.Button(
                form_container,
                text="Auswählen…",
                command=lambda idx=index - 1: self._open_reminder_picker(idx),
            ).grid(row=row, column=2, padx=(8, 0), pady=3)
            row += 1

        ttk.Label(form_container, text="Terminbeschreibung").grid(row=row, column=0, columnspan=3, sticky="w", pady=(10, 4))
        row += 1
        self.description_text = tk.Text(form_container, height=8, wrap="word", font=("Segoe UI", 10), undo=True)
        self.description_text.grid(row=row, column=0, columnspan=3, sticky="nsew")
        form_container.rowconfigure(row, weight=1)

        row += 1
        form_buttons = ttk.Frame(form_container)
        form_buttons.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        ttk.Button(form_buttons, text="Termin hinzufügen", style="Accent.TButton", command=self._add_appointment).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(form_buttons, text="Auswahl aktualisieren", command=self._update_selected).pack(
            side="left", fill="x", expand=True, padx=8
        )
        ttk.Button(form_buttons, text="Felder leeren", command=self._clear_form).pack(side="left", fill="x", expand=True)

        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(1, weight=1)
        top_list = ttk.Frame(list_container)
        top_list.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        top_list.columnconfigure(0, weight=1)
        self.count_label = ttk.Label(top_list, text="0 / 100 Termine", font=("Segoe UI", 11, "bold"))
        self.count_label.grid(row=0, column=0, sticky="w")

        tree_frame = ttk.Frame(list_container)
        tree_frame.grid(row=1, column=0, sticky="nsew")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(
            tree_frame,
            columns=("date", "time", "duration", "title", "reminders"),
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("date", text="Datum")
        self.tree.heading("time", text="Zeit")
        self.tree.heading("duration", text="Dauer")
        self.tree.heading("title", text="Titel")
        self.tree.heading("reminders", text="Erinnerungen")
        self.tree.column("date", width=95, anchor="center", stretch=False)
        self.tree.column("time", width=65, anchor="center", stretch=False)
        self.tree.column("duration", width=80, anchor="center", stretch=False)
        self.tree.column("title", width=260, anchor="w")
        self.tree.column("reminders", width=115, anchor="center", stretch=False)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Double-1>", self._on_tree_select)

        list_buttons = ttk.Frame(list_container)
        list_buttons.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(list_buttons, text="Ausgewählten löschen", command=self._delete_selected).pack(side="left")
        ttk.Button(list_buttons, text="Alle Termine löschen", command=self._delete_all).pack(side="left", padx=8)
        ttk.Button(list_buttons, text="Speichern", style="Accent.TButton", command=self._save).pack(side="right")

        footer = ttk.Frame(self, padding=(16, 4, 16, 12))
        footer.grid(row=2, column=0, sticky="ew")
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.status_var).grid(row=0, column=0, sticky="w")
        ttk.Label(footer, text=str(output_path()), font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", pady=(2, 0))

    def _open_calendar(self) -> None:
        CalendarDialog(self, self.date_var.get(), self.date_var.set)

    def _open_time_picker(self) -> None:
        TimeDialog(self, self.time_var.get(), self.time_var.set)

    def _open_reminder_picker(self, index: int) -> None:
        ReminderDialog(self, self.reminder_vars[index].get(), self.reminder_vars[index].set)

    def _appointment_from_form(self) -> Appointment:
        return validate_appointment(
            Appointment(
                emoji=self.emoji_var.get(),
                title=self.title_var.get(),
                date_text=self.date_var.get(),
                time_text=self.time_var.get(),
                duration_minutes=self.duration_var.get(),
                reminders=[variable.get() for variable in self.reminder_vars],
                description=self.description_text.get("1.0", "end-1c"),
            )
        )

    def _add_appointment(self) -> None:
        if len(self.appointments) >= MAX_APPOINTMENTS:
            messagebox.showwarning("Limit erreicht", f"Es können maximal {MAX_APPOINTMENTS} Termine angelegt werden.", parent=self)
            return
        try:
            appointment = self._appointment_from_form()
        except ValueError as exc:
            messagebox.showerror("Eingabe prüfen", str(exc), parent=self)
            return

        self.appointments.append(appointment)
        # Update only the new row rather than redrawing all existing appointments.
        self.tree.insert("", "end", values=self._tree_values(appointment))
        self._update_count()
        self._clear_form(keep_date_time=True)
        self.status_var.set(f"Termin hinzugefügt. {len(self.appointments)} / {MAX_APPOINTMENTS} Termine vorhanden.")

    def _update_selected(self) -> None:
        if self.selected_index is None or not (0 <= self.selected_index < len(self.appointments)):
            messagebox.showinfo("Keine Auswahl", "Bitte zuerst einen Termin in der Liste auswählen.", parent=self)
            return
        try:
            appointment = self._appointment_from_form()
        except ValueError as exc:
            messagebox.showerror("Eingabe prüfen", str(exc), parent=self)
            return

        index = self.selected_index
        self.appointments[index] = appointment
        self.tree.item(self.tree.get_children()[index], values=self._tree_values(appointment))
        self.status_var.set("Ausgewählter Termin wurde aktualisiert.")

    def _delete_selected(self) -> None:
        if self.selected_index is None or not (0 <= self.selected_index < len(self.appointments)):
            messagebox.showinfo("Keine Auswahl", "Bitte zuerst einen Termin in der Liste auswählen.", parent=self)
            return
        appointment = self.appointments[self.selected_index]
        if not messagebox.askyesno("Termin löschen", f"„{appointment.full_title}“ wirklich löschen?", parent=self):
            return
        selected_item = self.tree.get_children()[self.selected_index]
        del self.appointments[self.selected_index]
        self.tree.delete(selected_item)
        self.selected_index = None
        self._update_count()
        self._clear_form(keep_date_time=True)
        self.status_var.set("Termin gelöscht.")

    def _delete_all(self) -> None:
        if not self.appointments:
            return
        if not messagebox.askyesno("Alle löschen", "Wirklich alle Termine aus der aktuellen Liste löschen?", parent=self):
            return
        self.appointments.clear()
        self.selected_index = None
        self._refresh_tree()
        self._clear_form(keep_date_time=True)
        self.status_var.set("Alle Termine aus der Liste wurden gelöscht. Datei noch nicht gespeichert.")

    def _clear_form(self, keep_date_time: bool = False) -> None:
        self.emoji_var.set("")
        self.title_var.set("")
        if not keep_date_time:
            self.date_var.set(date.today().strftime(DATE_FORMAT))
            self.time_var.set(datetime.now().strftime(TIME_FORMAT))
        self.duration_var.set(str(DEFAULT_DURATION_MINUTES))
        for variable in self.reminder_vars:
            variable.set("")
        self.description_text.delete("1.0", "end")
        self.selected_index = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def _on_tree_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        if not (0 <= index < len(self.appointments)):
            return
        self.selected_index = index
        appointment = self.appointments[index]
        self.emoji_var.set(appointment.emoji)
        self.title_var.set(appointment.title)
        self.date_var.set(appointment.date_text)
        self.time_var.set(appointment.time_text)
        self.duration_var.set(str(appointment.duration_minutes))
        for idx, variable in enumerate(self.reminder_vars):
            variable.set(appointment.reminders[idx] if idx < len(appointment.reminders) else "")
        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", appointment.description)
        self.status_var.set(f"Termin {index + 1} ausgewählt.")

    @staticmethod
    def _tree_values(appointment: Appointment) -> Tuple[str, str, str, str, str]:
        reminder_count = len(appointment.reminders) if appointment.reminders else 1
        reminder_label = f"{reminder_count}" + (" (auto)" if not appointment.reminders else "")
        return (
            appointment.date_text,
            appointment.time_text,
            f"{appointment.duration_minutes} Min.",
            appointment.full_title,
            reminder_label,
        )

    def _update_count(self) -> None:
        self.count_label.config(text=f"{len(self.appointments)} / {MAX_APPOINTMENTS} Termine")

    def _refresh_tree(self, select_index: Optional[int] = None) -> None:
        self.tree.delete(*self.tree.get_children())
        for appointment in self.appointments:
            self.tree.insert(
                "",
                "end",
                values=self._tree_values(appointment),
            )
        self._update_count()

        if select_index is not None and 0 <= select_index < len(self.appointments):
            item = self.tree.get_children()[select_index]
            self.tree.selection_set(item)
            self.tree.focus(item)
            self.tree.see(item)
            self.selected_index = select_index

    def _save(self) -> None:
        try:
            destination = save_appointments(self.appointments)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Speichern fehlgeschlagen", f"Termine.txt konnte nicht gespeichert werden:\n{exc}", parent=self)
            return
        self.status_var.set(f"Gespeichert: {destination.name} ({len(self.appointments)} Termine)")
        messagebox.showinfo("Gespeichert", f"{len(self.appointments)} Termine wurden in\n{destination}\ngespeichert.", parent=self)

    def _load_existing_file(self) -> None:
        try:
            loaded = load_appointments()
        except OSError as exc:
            self.status_var.set(f"Vorhandene Termine.txt konnte nicht gelesen werden: {exc}")
            return

        if loaded:
            self.appointments = loaded
            self._refresh_tree()
            self.status_var.set(f"{len(loaded)} vorhandene Termine aus Termine.txt geladen.")
        else:
            self._refresh_tree()

    def _on_close(self) -> None:
        self.destroy()


def main() -> None:
    app = AppointmentApp()
    app.mainloop()


if __name__ == "__main__":
    main()
