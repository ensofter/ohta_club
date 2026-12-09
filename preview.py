"""Loopback-only temporary preview, test data only, no access/body logging."""
import tempfile
from pathlib import Path
from werkzeug.serving import WSGIRequestHandler, run_simple
from app import create_app

class QuietHandler(WSGIRequestHandler):
    def log(self, type, message, *args):
        pass

if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='okhta-preview-') as directory:
        app = create_app(Path(directory) / 'leads.sqlite3')
        print('Private temporary preview: http://127.0.0.1:8765 (test data only)', flush=True)
        run_simple('127.0.0.1', 8765, app, use_debugger=False, use_reloader=False,
                   request_handler=QuietHandler)
