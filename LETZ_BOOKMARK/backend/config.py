from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / 'frontend'
VERSION = '1.1.0'
try:
    from letz_fetz.config import detect_threads
except ImportError:
    def detect_threads():
        counter = getattr(os, "process_cpu_count", None)
        count = counter() if counter else None
        if not count:
            try: count = len(os.sched_getaffinity(0))
            except (AttributeError, OSError): count = os.cpu_count()
        count = max(1, count or 1)
        return count, max(1, count - 1)
LOGICAL_THREADS, WORKERS = detect_threads()
MAX_REQUEST = 128 * 1024 * 1024
