"""Hintergrund-Threads der GUI: Thumbnails laden und Stapel ausführen.

Die GUI bleibt dabei jederzeit bedienbar (keine Arbeit im Haupt-Thread).
"""
from __future__ import annotations

import threading
from time import monotonic
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from .. import config as C
from ..batch import run_batch
from ..imaging import make_thumbnail
from ..progress import format_bytes


class ThumbLoader(QThread):
    """Erzeugt Vorschaubilder parallel mit Threads-1 Threads.

    Pillow gibt das GIL beim Dekodieren frei, JPEGs werden per DCT-Skalierung
    direkt verkleinert dekodiert -> Threads skalieren hier sehr gut.
    """

    loaded = Signal(int, int, QImage, dict)     # Generation, Index, Bild, Info
    failed = Signal(int, int, str)
    progress = Signal(int, int, int)            # Generation, fertig, gesamt

    def __init__(self, generation: int, paths: list[str], workers: int, parent=None):
        super().__init__(parent)
        self.generation = generation
        self.paths = paths
        self.workers = workers
        self._stop = threading.Event()

    def stop(self) -> None:
        self._stop.set()

    def run(self) -> None:
        """Begrenzt gleichzeitig vorgemerkte Aufgaben auf 2 × Worker.

        So wachsen ThreadPool-Futures bei sehr großen Bildordnern nicht
        proportional zur Bildanzahl. Die Reihenfolge der Signale bleibt wie
        bisher von der tatsächlichen Fertigstellung abhängig.
        """
        total = len(self.paths)
        done = 0
        next_progress = 0.0
        active_workers = max(1, self.workers)
        executor = ThreadPoolExecutor(max_workers=active_workers)
        pending = {}
        source = enumerate(self.paths)

        def submit_next() -> bool:
            if self._stop.is_set():
                return False
            try:
                index, path = next(source)
            except StopIteration:
                return False
            pending[executor.submit(make_thumbnail, path, C.THUMB_SIZE)] = index
            return True

        stopped = False
        try:
            for _ in range(min(total, active_workers * 2)):
                submit_next()
            while pending:
                if self._stop.is_set():
                    stopped = True
                    break
                finished, _ = wait(tuple(pending), timeout=0.1, return_when=FIRST_COMPLETED)
                for future in finished:
                    index = pending.pop(future)
                    if self._stop.is_set():
                        stopped = True
                        break
                    try:
                        thumb = future.result()
                        image = QImage(thumb["rgba"], thumb["w"], thumb["h"],
                                       thumb["w"] * 4, QImage.Format.Format_RGBA8888).copy()
                        info = {key: thumb[key] for key in ("width", "height", "format", "bytes")}
                        info["label"] = (f'{thumb["width"]}×{thumb["height"]}'
                                         f' · {format_bytes(thumb["bytes"])}')
                        self.loaded.emit(self.generation, index, image, info)
                    except Exception as exc:  # noqa: BLE001
                        self.failed.emit(self.generation, index, f"{type(exc).__name__}: {exc}")
                    done += 1
                    now = monotonic()
                    if done == total or now >= next_progress:
                        self.progress.emit(self.generation, done, total)
                        next_progress = now + 0.05
                    submit_next()
                if stopped:
                    break
        finally:
            executor.shutdown(wait=not stopped, cancel_futures=stopped)


class BatchRunner(QThread):
    """Führt den Stapel in Threads-1 Worker-Prozessen aus und meldet jedes Ergebnis."""

    result = Signal(dict)
    finished_all = Signal(bool)                 # True = vollständig, False = abgebrochen

    def __init__(self, jobs: list[dict], workers: int, parent=None):
        super().__init__(parent)
        self.jobs = jobs
        self.workers = workers
        self._stop = threading.Event()

    def stop(self) -> None:
        self._stop.set()

    def run(self) -> None:
        complete = run_batch(self.jobs, self.workers, self.result.emit, self._stop)
        self.finished_all.emit(complete)
