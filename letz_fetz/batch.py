"""Stapelverarbeitung: verteilt alle Bilder auf Threads-1 Worker-Prozesse.

Warum Prozesse? Python-Threads teilen sich das GIL; echte Parallelität über
alle logischen Kerne liefern nur getrennte Prozesse. Innerhalb eines Bildes
arbeiten zusätzlich Threads (parallele Suchstützstellen, siehe compressor.py),
sobald weniger Bilder als Worker anstehen.
"""
from __future__ import annotations

import glob
import multiprocessing as mp
import os
import threading
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from typing import Callable

from . import config as C
from .files import output_dir, plan_outputs
from .processor import init_worker, process_job, threads_per_job


def build_jobs(paths: list[str], folder: str, mode: str, level: int | None,
               target: str | None, workers: int) -> tuple[str, list[dict]]:
    out_dir = output_dir(folder)
    os.makedirs(out_dir, exist_ok=True)
    dsts = plan_outputs(paths, out_dir, mode, target)
    active = max(1, min(workers, len(paths), 61 if os.name == "nt" else workers))
    base, remainder = divmod(max(1, workers), active)
    jobs = [dict(src=s, dst=d, mode=mode, level=level, target=target,
                 threads=base + (i < remainder and len(paths) <= active))
            for i, (s, d) in enumerate(zip(paths, dsts))]
    return out_dir, jobs


def pixel_weight(path: str) -> int:
    """Rechenaufwand eines Bildes ~ Pixelanzahl (nur Dateikopf wird gelesen)."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            return max(1, im.width * im.height)
    except Exception:  # noqa: BLE001
        return 1


def run_batch(jobs: list[dict], workers: int, on_result: Callable[[dict], None],
              stop: threading.Event | None = None) -> bool:
    """Führt alle Aufträge aus. Rückgabe False, wenn abgebrochen wurde."""
    if not jobs:
        return True
    stop = stop or threading.Event()
    ctx = mp.get_context("spawn")          # sicher mit Qt und auf allen Systemen gleich
    active_workers = max(1, min(workers, len(jobs), 61 if os.name == "nt" else workers))
    pool = ProcessPoolExecutor(max_workers=active_workers,
                               mp_context=ctx, initializer=init_worker)
    pending: dict = {}
    source = iter(jobs)
    aborted = False

    def submit_next() -> bool:
        if stop.is_set():
            return False
        try:
            job = next(source)
        except StopIteration:
            return False
        pending[pool.submit(process_job, job)] = job
        return True

    try:
        # Höchstens zwei wartende/aktive Aufträge je Prozess statt alle
        # Dateien gleichzeitig in die ProcessPool-Queue einzustellen.
        for _ in range(min(len(jobs), 2 * active_workers)):
            submit_next()
        completed = 0
        while pending:
            if stop.is_set():
                aborted = True
                break
            done, _ = wait(tuple(pending), timeout=0.25, return_when=FIRST_COMPLETED)
            for future in done:
                job = pending.pop(future)
                try:
                    result = future.result()
                except Exception as exc:  # noqa: BLE001
                    result = dict(src=job["src"], dst=job["dst"], ok=False,
                                  error=f"Worker-Fehler: {exc}", in_bytes=0,
                                  out_bytes=0, pixels=0, ssim=None, method="",
                                  target_bytes=None, reached=False,
                                  guard_limited=False, note="", seconds=0.0)
                on_result(result)
                completed += 1
                submit_next()
        # Auch wenn die letzte aktive Arbeit gerade fertig wurde, könnte
        # nach einem Abbruch noch ein unbearbeiteter Rest existieren.
        aborted = aborted or (stop.is_set() and completed < len(jobs))
    finally:
        if aborted:
            processes = list((getattr(pool, "_processes", None) or {}).values())
            for proc in processes:
                try:
                    proc.terminate()
                except Exception:  # noqa: BLE001
                    pass
            pool.shutdown(wait=True, cancel_futures=True)
            _remove_partials(jobs)
        else:
            pool.shutdown(wait=True)
    return not aborted


def _remove_partials(jobs: list[dict]) -> None:
    """Nach einem Abbruch: unvollständige Temporärdateien entfernen."""
    for folder in {os.path.dirname(j["dst"]) for j in jobs}:
        for tmp in glob.glob(os.path.join(folder, ".letzfetz_*.part")):
            try:
                os.remove(tmp)
            except OSError:
                pass


def summarize(results: list[dict], total_jobs: int) -> dict:
    ok = [r for r in results if r["ok"]]
    in_b = sum(r["in_bytes"] for r in ok)
    out_b = sum(r["out_bytes"] for r in ok)
    ssims = [r["ssim"] for r in ok if r.get("ssim") is not None]
    return dict(
        total=total_jobs, done=len(ok), failed=len(results) - len(ok),
        in_bytes=in_b, out_bytes=out_b,
        saved_pct=(100.0 * (1 - out_b / in_b)) if in_b else 0.0,
        reached=sum(1 for r in ok if r["reached"] and r.get("target_bytes") is not None),
        guard_limited=sum(1 for r in ok if r["guard_limited"]),
        min_ssim=min(ssims) if ssims else None,
        errors=[(os.path.basename(r["src"]), r["error"]) for r in results if not r["ok"]],
    )


def worker_count() -> int:
    return C.detect_threads()[1]
