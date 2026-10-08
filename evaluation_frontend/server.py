from __future__ import annotations

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8777)
    args = parser.parse_args()

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *handler_args, **handler_kwargs):
            super().__init__(*handler_args, directory=str(ROOT), **handler_kwargs)

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f'ClimateKG evaluation dashboard: http://{args.host}:{args.port}/')
    server.serve_forever()


if __name__ == '__main__':
    main()
