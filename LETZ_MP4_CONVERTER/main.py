import argparse
import queue
import threading
import webbrowser
from pathlib import Path

from app.controller import Controller
from app.server import create_server


def main():
    parser = argparse.ArgumentParser(description='L.E.T.Z. MP4 CONVERTER')
    parser.add_argument('--no-browser', action='store_true', help='Browser nicht automatisch öffnen')
    args = parser.parse_args()
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.title('L.E.T.Z. MP4 CONVERTER')
    pending = queue.Queue()
    dialog_guard = threading.Lock()

    def dialog(kind):
        if not dialog_guard.acquire(blocking=False):
            raise RuntimeError('Ein Windows-Auswahlfenster ist bereits geöffnet.')
        try:
            result = queue.Queue(maxsize=1)
            pending.put((kind, result))
            ok, value = result.get()
            if not ok:
                raise RuntimeError(value)
            return value
        finally:
            dialog_guard.release()

    def process_dialogs():
        try:
            kind, result = pending.get_nowait()
        except queue.Empty:
            root.after(100, process_dialogs)
            return
        try:
            root.attributes('-topmost', True)
            root.update_idletasks()
            if kind in ('folder', 'tools'):
                value = filedialog.askdirectory(parent=root, mustexist=True, title='FFmpeg-bin-Ordner auswählen' if kind == 'tools' else 'MP4-Ordner auswählen (inkl. Unterordner)')
                value = [value] if value else []
            elif kind == 'mp3':
                value = filedialog.askopenfilename(parent=root, title='MP3-Datei zum Trimmen auswählen', filetypes=[('MP3-Audio', '*.mp3')])
                value = [value] if value else []
            elif kind == 'single':
                value = filedialog.askopenfilename(parent=root, title='MP4-Datei auswählen', filetypes=[('MP4-Videos', '*.mp4')])
                value = [value] if value else []
            else:
                value = list(filedialog.askopenfilenames(parent=root, title='MP4-Dateien auswählen', filetypes=[('MP4-Videos', '*.mp4')]))
            result.put((True, value))
        except Exception as e:
            result.put((False, str(e)))
        finally:
            root.attributes('-topmost', False)
            root.after(100, process_dialogs)

    controller = Controller(Path(__file__).resolve().parent)
    server, url = create_server(controller, dialog)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f'\nL.E.T.Z. MP4 CONVERTER 1.0.4\n{url}\nZum Beenden Strg+C. Laufende Konvertierungen werden beendet.\n', flush=True)
    if not args.no_browser:
        threading.Thread(target=lambda: webbrowser.open_new_tab(url), daemon=True).start()
    root.after(100, process_dialogs)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        controller.close()
        try:
            root.destroy()
        except tk.TclError:
            pass


if __name__ == '__main__':
    main()
