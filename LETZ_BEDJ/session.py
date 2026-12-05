"""One loopback HTTP session for the integrated BEDJ page."""
from threading import Event, Thread
from . import app


class BedjSession:
    def __init__(self, dialog):
        self.server = app.Server(('127.0.0.1', 0), app.Handler, dialog=dialog, native=True)
        self.url = f'http://127.0.0.1:{self.server.server_port}{app.PREFIX}/'
        self.thread = Thread(target=self.server.serve_forever, kwargs={'poll_interval': .1}, daemon=True)
        self.server.config_ready = Event()
        def load():
            try: app.load_config()
            finally: self.server.config_ready.set()
        self.config_thread = Thread(target=load, daemon=True)
        self.thread.start()
        self.config_thread.start()
        self.closed = False

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.server.stopping.set()
        for deck in app.JOBS:
            app.cancel(deck)
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        # Do not destroy the process-wide pool here: a later page can reuse it.
        # Active analysis is cancelled and subprocess resources are released by waveform().
