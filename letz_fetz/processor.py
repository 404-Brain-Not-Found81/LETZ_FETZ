"""Bearbeitung eines einzelnen Bildes (läuft in einem eigenen Worker-Prozess).

Dieses Modul importiert bewusst kein Qt: Die Worker werden per "spawn"
gestartet und laden nur die für den jeweiligen Auftrag benötigten Bildbibliotheken.
"""
from __future__ import annotations

import os
import time
import traceback

from . import config as C
from .files import copy_atomic, write_atomic


def init_worker() -> None:
    """Initialisierung jedes Worker-Prozesses."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = C.MAX_IMAGE_PIXELS


def threads_per_job(workers: int, jobs: int) -> int:
    """Gibt es weniger Bilder als Worker, erhält jedes Bild die freien Threads
    für parallele Stützstellen der Suche - so bleiben alle Threads-1 ausgelastet."""
    active = max(1, min(workers, jobs))
    return max(1, workers // active)


def _result(job: dict, **kw) -> dict:
    base = dict(src=job["src"], dst=job["dst"], ok=True, error=None, in_bytes=0, out_bytes=0,
                pixels=0, ssim=None, method="", target_bytes=None, reached=True,
                guard_limited=False, note="", seconds=0.0)
    base.update(kw)
    return base


def process_job(job: dict) -> dict:
    """job = {src, dst, mode, level, target, threads}  ->  Ergebnis-Dict."""
    t0 = time.perf_counter()
    threads = max(1, int(job.get("threads", 1)))
    src = None
    try:
        from .imaging import codec_for_target, load_source, prepare

        # Dateikopf genügt für byteidentische Übernahme; Bild erst bei Bedarf dekodieren.
        src = load_source(job["src"], load_pixels=False)
        mode = job["mode"]
        if mode == C.MODE_COMPRESS:
            if src.codec not in ("JPEG", "PNG", "WEBP"):
                raise ValueError(f"Format {src.codec} kann nicht komprimiert werden")
            out_codec = src.codec
        else:
            out_codec = codec_for_target(job["target"])
        same_codec = out_codec == src.codec
        common = dict(in_bytes=src.file_size, pixels=src.pixels)

        # ICO verlangt feste Auflösungen und Transparenz. Die reguläre SSIM-
        # Suche setzt identische Abmessungen voraus und ist hier nicht anwendbar.
        if out_codec == "ICO":
            from .imaging import encode_ico
            target = int(src.file_size * (100 - int(job["level"])) / 100) if mode == C.MODE_BOTH else None
            data = encode_ico(src, target)
            write_atomic(job["dst"], data)
            return _result(job, out_bytes=len(data), method="ICO RGBA · 7 Auflösungen",
                           target_bytes=target, reached=target is None or len(data) <= target,
                           note="Feste Icon-Größen; keine SSIM-Messung" +
                                ("; animiert: erstes Bild" if src.animated else ""),
                           seconds=time.perf_counter() - t0, **common)

        # Gleicher Codec bei reiner Konvertierung (z. B. jpg -> jpeg): Bytes 1:1 übernehmen
        if mode == C.MODE_CONVERT and same_codec:
            src.image.close()
            copy_atomic(job["src"], job["dst"])
            return _result(job, out_bytes=src.file_size, ssim=1.0, method="1:1 übernommen (gleiches Format)",
                           seconds=time.perf_counter() - t0, **common)

        # Animationen würden beim Komprimieren im selben Format verloren gehen
        if src.animated and same_codec:
            src.image.close()
            copy_atomic(job["src"], job["dst"])
            return _result(job, out_bytes=src.file_size, ssim=1.0, method="unverändert übernommen",
                           note="animiert", reached=False, seconds=time.perf_counter() - t0, **common)

        prep = prepare(src, out_codec, transpose=not same_codec)

        if mode == C.MODE_CONVERT:
            from .imaging import convert_rung
            rung = convert_rung(out_codec, prep, src)
            data = rung.encode()
            write_atomic(job["dst"], data)
            return _result(job, out_bytes=len(data), method=rung.label,
                           ssim=1.0 if rung.lossless else None,
                           note="animiert: erstes Bild" if src.animated else "",
                           seconds=time.perf_counter() - t0, **common)

        # Komprimieren bzw. Kombi: Zielgröße relativ zur Originaldatei
        level = int(job["level"])
        target = int(src.file_size * (100 - level) / 100)
        from .compressor import choose
        from .imaging import ladder_for
        from .quality import Reference, cv2
        if cv2 is not None:
            cv2.setNumThreads(1)  # vermeidet Überbuchung mit den Codec-Worker-Threads
        rungs = ladder_for(out_codec, prep, src)
        ref = Reference(prep.image)
        pick = choose(rungs, target, ref, C.SSIM_GUARD, threads=threads)

        if same_codec and len(pick.data) >= src.file_size:
            # Ohne Qualitätsverlust nicht kleiner möglich: Original bleibt die beste Datei
            copy_atomic(job["src"], job["dst"])
            return _result(job, out_bytes=src.file_size, ssim=1.0, method="Original (bereits optimal)",
                           target_bytes=target, reached=False, guard_limited=True,
                           seconds=time.perf_counter() - t0, **common)

        write_atomic(job["dst"], pick.data)
        return _result(job, out_bytes=len(pick.data), ssim=pick.ssim, method=pick.label,
                       target_bytes=target, reached=pick.reached, guard_limited=pick.guard_limited,
                       note="animiert: erstes Bild" if src.animated else "",
                       seconds=time.perf_counter() - t0, **common)
    except Exception as exc:  # noqa: BLE001 - jeder Fehler wird pro Datei gemeldet
        return _result(job, ok=False, error=f"{type(exc).__name__}: {exc}",
                       note=traceback.format_exc(limit=3), reached=False,
                       seconds=time.perf_counter() - t0,
                       in_bytes=os.path.getsize(job["src"]) if os.path.exists(job["src"]) else 0)
    finally:
        if src is not None:
            src.image.close()

