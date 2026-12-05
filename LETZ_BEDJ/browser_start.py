"""Prefer the most recently foregrounded visible Windows browser; fallback default."""
import os
import subprocess
import webbrowser


def open_tab(url):
    if os.name == 'nt':
        try:
            import ctypes as c
            from ctypes import wintypes as w
            from pathlib import Path
            user = c.WinDLL('user32', use_last_error=True)
            kernel = c.WinDLL('kernel32', use_last_error=True)
            callback_type = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
            user.EnumWindows.argtypes = [callback_type, w.LPARAM]
            user.IsWindowVisible.argtypes = [w.HWND]
            user.GetWindowThreadProcessId.argtypes = [w.HWND,c.POINTER(w.DWORD)]
            kernel.OpenProcess.argtypes = [w.DWORD,w.BOOL,w.DWORD]
            kernel.OpenProcess.restype = w.HANDLE
            kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]
            kernel.CloseHandle.argtypes = [w.HANDLE]
            found=[]
            supported={'chrome.exe','msedge.exe','firefox.exe','brave.exe','opera.exe','vivaldi.exe','waterfox.exe','chromium.exe','librewolf.exe'}
            @callback_type
            def visit(hwnd, _):
                if not user.IsWindowVisible(hwnd): return True
                pid=w.DWORD(); user.GetWindowThreadProcessId(hwnd,c.byref(pid))
                handle=kernel.OpenProcess(0x1000,False,pid.value)
                if not handle: return True
                try:
                    buf=c.create_unicode_buffer(32768); size=w.DWORD(len(buf))
                    if kernel.QueryFullProcessImageNameW(handle,0,buf,c.byref(size)) and Path(buf.value).name.lower() in supported:
                        found.append(buf.value); return False
                finally: kernel.CloseHandle(handle)
                return True
            user.EnumWindows(visit,0)
            if found:
                name=Path(found[0]).name.lower()
                args=[found[0], '-new-tab',url] if name in {'firefox.exe','waterfox.exe','librewolf.exe'} else [found[0],url]
                subprocess.Popen(args); return True
        except (OSError, AttributeError, ValueError):
            pass
    return webbrowser.open(url,new=2,autoraise=True)
