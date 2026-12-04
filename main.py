"""LETZ_FETZ – Einstiegspunkt.

Bewusst schlank: Worker-Prozesse (spawn) importieren dieses Modul erneut und
sollen dabei weder Qt noch die GUI laden.
"""
import multiprocessing
import sys


def main() -> int:
    multiprocessing.freeze_support()            # nötig für gebündelte .exe-Versionen
    from letz_fetz.gui.app import run
    return run()


if __name__ == "__main__":
    sys.exit(main())
