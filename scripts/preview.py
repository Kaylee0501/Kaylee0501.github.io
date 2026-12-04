#!/usr/bin/env python3
"""Serve generated pages; rebuild changed sources on browser refresh. No subprocesses."""
import argparse
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
import signal
import sys

from build import ROOT, build


def source_stamp():
    return tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size)
                 for folder in ('content', 'templates', 'assets', 'static')
                 for p in sorted((ROOT / folder).rglob('*')) if p.is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    output = build()
    last_stamp = source_stamp()
    stop = False

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            nonlocal last_stamp
            current = source_stamp()
            if current != last_stamp:
                try:
                    build()
                    last_stamp = current
                    print('Rebuilt changed content.', flush=True)
                except Exception as error:
                    # Keep the last good files, but make errors visible to the editor.
                    self.send_error(500, 'Build failed; fix the content and refresh.', explain=str(error))
                    print(f'Build failed: {error}', file=sys.stderr, flush=True)
                    return
            super().do_GET()

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

        def list_directory(self, path):
            self.send_error(404, 'No page at this path')
            return None

    def request_stop(*_):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    with HTTPServer(('127.0.0.1', args.port), partial(Handler, directory=str(output))) as server:
        server.timeout = .5
        print(f'Preview ready: http://127.0.0.1:{args.port}/ (save content, then refresh)', flush=True)
        while not stop:
            server.handle_request()
    print('Preview stopped.', flush=True)


if __name__ == '__main__':
    main()
