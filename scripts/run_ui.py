#!/usr/bin/env python3
"""Start the local lexicon UI and read-only tools API; no Ollama or API key needed."""

import argparse
import errno
import socket
import sys
import threading
import webbrowser
from pathlib import Path


def bind_available_port(first_port):
    """Try consecutive ports and reserve the bound socket until the server takes over."""
    for port in range(first_port, 65536):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
            return sock
        except OSError as exc:
            sock.close()
            if exc.errno != errno.EADDRINUSE:
                raise
    raise OSError("No port is available. Use --port to choose a lower starting port.")


def open_when_ready(server, url, stopped):
    """Open the browser only after startup; stop waiting if the server exits."""
    while not stopped.wait(0.1):
        if server.started:
            webbrowser.open(url)
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000,
                        help="Starting port; automatically try the next if occupied (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Start without opening a browser")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import uvicorn
    from web.server import create_app

    with bind_available_port(args.port) as sock:
        port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        if port != args.port:
            print(f"Port {args.port} is occupied. Using port {port} instead.", flush=True)
        print(f"Lexicon UI: {url}", flush=True)
        print(f"Tool API docs: {url}/docs", flush=True)
        server = uvicorn.Server(uvicorn.Config(
            create_app(), host="127.0.0.1", port=port, log_level="info"
        ))
        stopped = threading.Event()
        if not args.no_browser:
            threading.Thread(target=open_when_ready,
                             args=(server, url, stopped), daemon=True).start()
        try:
            # Pass the reserved socket directly to the server to avoid a port-selection race.
            server.run(sockets=[sock])
        finally:
            stopped.set()


if __name__ == "__main__":
    main()
