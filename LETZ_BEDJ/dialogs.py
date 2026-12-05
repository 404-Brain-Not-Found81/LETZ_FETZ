"""Native dialogs in a separate process (Tk runs on its main thread)."""
import json
import sys
import tkinter as tk
from tkinter import filedialog

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    try:
        mode = sys.argv[1]
        if mode == 'files':
            value = list(filedialog.askopenfilenames(parent=root, title='MP3 / MP4 auswählen', filetypes=[('Medien', '*.mp3 *.mp4'), ('MP3', '*.mp3'), ('MP4', '*.mp4')]))
        else:
            value = filedialog.askdirectory(parent=root, title='FFmpeg-bin-Ordner auswählen' if mode == 'ffmpeg' else 'Medienordner auswählen', mustexist=True)
        print(json.dumps(value, ensure_ascii=True))
    finally:
        root.destroy()
