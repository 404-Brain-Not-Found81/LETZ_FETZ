"""Local converter session, shared by the embedded Qt page and its HTTP API."""
from pathlib import Path
from threading import Lock, Thread

from .app.controller import Controller
from .app.server import create_server


class ConverterSession:
    def __init__(self, dialog):
        self.controller = Controller(Path(__file__).resolve().parent)
        self.server = None
        self._closed = False
        self._guard = Lock()
        try:
            self.server, self.url = create_server(self.controller, dialog)
            self.thread = Thread(target=self.server.serve_forever, kwargs={'poll_interval': .1},
                                 name='LETZ-MP4-HTTP', daemon=True)
            self.thread.start()
        except BaseException:
            if self.server is not None:
                self.server.server_close()
            self.controller.close()
            raise

    def busy(self):
        c = self.controller
        with c.lock:
            return bool(c.busy or c.active or c.waiting or
                        any(j['status'] in ('queued', 'analyzing', 'converting') for j in c.jobs))

    def close(self):
        with self._guard:
            if self._closed:
                return
            self._closed = True
            with self.controller.lock:
                self.controller.closed = True
            self.server.shutdown()
            self.server.server_close()
            self.thread.join()
            self.controller.close()
