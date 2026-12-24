"""Serve only the local design gallery and its template editor."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "/": ROOT / "output" / "previews" / "all_designs" / "all_196_designs_preview.html",
    "/all-design-previews": ROOT / "output" / "previews" / "all_designs" / "all_196_designs_preview.html",
    "/aivideo/design_stage_v28.html": ROOT / "aivideo" / "design_stage_v28.html",
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        file_path = FILES.get(path)
        if file_path is None or not file_path.is_file():
            self.send_error(404)
            return
        payload = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print("design-preview: " + fmt % args)


if __name__ == "__main__":
    print("Design preview server on http://127.0.0.1:8082")
    ThreadingHTTPServer(("127.0.0.1", 8082), Handler).serve_forever()
