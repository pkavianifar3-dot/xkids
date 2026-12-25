from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


SITE = Path(__file__).resolve().parents[1] / 'site'


class PagesHandler(SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        fallback = SITE / '404.html'
        if code != 404 or not fallback.is_file():
            return super().send_error(code, message, explain)
        body = fallback.read_bytes()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)


if __name__ == '__main__':
    with ThreadingHTTPServer(
        ('127.0.0.1', 4173), partial(PagesHandler, directory=SITE)
    ) as server:
        server.serve_forever()
