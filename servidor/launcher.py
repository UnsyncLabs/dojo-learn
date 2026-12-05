# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Run the installed Dojo on loopback and open its browser page."""

import argparse
import errno
import logging
import os
import socket
import sys
import webbrowser
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import Thread

from servidor.paths import WEB, data_dir

HOST = "127.0.0.1"
PREFERRED_PORT = 8810


def listener(port=None):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if sys.platform == "win32":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if port is not None:
            sock.bind((HOST, port))
            sock.listen()
            return sock
        try:
            sock.bind((HOST, PREFERRED_PORT))
            sock.listen()
        except OSError as exc:
            busy = exc.errno == errno.EADDRINUSE or getattr(exc, "winerror", None) in (10048, 10013)
            if not busy:
                raise
            sock.bind((HOST, 0))
            sock.listen()
        return sock
    except BaseException:
        sock.close()
        raise


def port_number(value):
    port = int(value)
    if not 0 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be between 0 and 65535")
    return port


def main():
    parser = argparse.ArgumentParser(prog="dojo", description="Start Dojo on this computer.")
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    parser.add_argument("--port", type=port_number, help="listen on this port (0 picks a free port)")
    commands = parser.add_subparsers(dest="command")
    download = commands.add_parser("bajar", help="download a Dojo challenge")
    download.add_argument("challenge", metavar="id-reto")
    download.add_argument("folder", metavar="carpeta", nargs="?", type=Path, default=Path("."))
    check = commands.add_parser("probar", help="run the downloaded challenge's tests")
    check.add_argument("folder", metavar="id-o-carpeta", nargs="?", type=Path, default=Path("."))
    args = parser.parse_args()
    if args.command:
        from servidor import practice_cli
        return practice_cli.run(args)
    if not (WEB / "dist/app.js").is_file():
        parser.exit(1, "Missing web/dist. Run npm ci && npm run build from the project root.\n")

    import uvicorn

    class DojoServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets=sockets)
            if self.started:
                if args.port is not None:
                    print(f"DOJO_PORT={port}", flush=True)
                if not args.no_browser:
                    Thread(target=webbrowser.open, args=(url,), daemon=True).start()

    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    logfile = root / "dojo.log"
    with listener(args.port) as sock:
        port = sock.getsockname()[1]
        os.environ["DOJO_PUERTO"] = str(port)
        url = f"http://{HOST}:{port}"
        config = uvicorn.Config("servidor.app:app", host=HOST, port=port, workers=1)
        logger = logging.getLogger("uvicorn")
        handler = RotatingFileHandler(logfile, maxBytes=1024 * 1024, backupCount=2, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
        try:
            logger.info("Dojo: %s | Log: %s", url, logfile)
            server = DojoServer(config)
            server.run(sockets=[sock])
            return 0 if server.started else 1
        finally:
            logger.removeHandler(handler)
            handler.close()
