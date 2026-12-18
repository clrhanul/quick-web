"""Serve files from a directory over HTTP without exposing hidden paths."""

import argparse
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from http_const import CONTENT_TYPE_HEADER, ERROR_CONTENT_TYPE, HTTP_FORBIDDEN, HTTP_NOT_FOUND


class SafeStaticHandler(SimpleHTTPRequestHandler):
    """HTTP handler that serves only visible files inside its configured root."""

    error_content_type = ERROR_CONTENT_TYPE

    def _resolve_request_path(self, path: str | None = None) -> Path | None:
        root = Path(self.directory or os.getcwd()).resolve()
        try:
            request_path = unquote(urlsplit(self.path if path is None else path).path, errors="strict")
        except (UnicodeDecodeError, ValueError):
            return None

        if "\\" in request_path or "\x00" in request_path:
            return None

        parts = request_path.split("/")
        reserved_names = {"CON", "PRN", "AUX", "NUL"}
        reserved_names.update(f"{prefix}{number}" for prefix in ("COM", "LPT") for number in range(1, 10))
        for part in parts:
            if part in {".", ".."} or part.startswith(".") or ":" in part:
                return None
            if part.endswith((".", " ")):
                return None
            if part.split(".", 1)[0].upper() in reserved_names:
                return None

        relative_parts = [part for part in parts if part]
        candidate = root.joinpath(*relative_parts)
        if not relative_parts or request_path.endswith("/"):
            candidate = candidate / "index.html"

        try:
            resolved = candidate.resolve(strict=False)
            resolved.relative_to(root)
        except (OSError, ValueError):
            return None

        if any(part.startswith(".") for part in resolved.relative_to(root).parts):
            return None
        return resolved

    def send_head(self):
        if self._resolve_request_path() is None:
            self.send_error(HTTP_NOT_FOUND, "File not found")
            return None
        return super().send_head()

    def send_header(self, keyword: str, value: str) -> None:
        if keyword.casefold() == CONTENT_TYPE_HEADER.casefold():
            keyword = CONTENT_TYPE_HEADER
        super().send_header(keyword, value)

    def translate_path(self, path: str) -> str:
        resolved = self._resolve_request_path(path)
        return str(resolved) if resolved is not None else str(Path(self.directory or os.getcwd()) / "__not_found__")

    def list_directory(self, path: str):
        self.send_error(HTTP_FORBIDDEN, "Directory listing is disabled")
        return None


def _resolve_directory(directory: str | os.PathLike[str]) -> Path:
    try:
        root = Path(directory).resolve(strict=True)
    except OSError as error:
        raise ValueError(f"cannot access directory: {error}") from error
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")
    return root


def _serve_directory(host: str, port: int, root: Path) -> None:
    handler = partial(SafeStaticHandler, directory=str(root))
    with ThreadingHTTPServer((host, port), handler) as server:
        print(f"Serving {root} at http://{host}:{port}/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping server.")


def run(
    host: str = "127.0.0.1",
    port: int = 8000,
    dir: str | os.PathLike[str] = ".",
) -> None:
    """Serve files from a directory until interrupted."""
    root = _resolve_directory(dir)
    _serve_directory(host, port, root)


def main(argv: list[str] | None = None) -> None:
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        run()
        return

    parser = argparse.ArgumentParser(prog="quick-web", description="Host files over HTTP.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    start_parser = subparsers.add_parser("start", help="start the web server")
    start_parser.add_argument("-H", "--host", default="127.0.0.1", help="interface to bind (default: 127.0.0.1)")
    start_parser.add_argument("-p", "--port", type=int, default=8000, help="port to bind (default: 8000)")
    start_parser.add_argument(
        "-d", "--directory", default=".", help="directory to serve (default: current directory)"
    )
    args = parser.parse_args(argv)

    try:
        root = _resolve_directory(args.directory)
    except ValueError as error:
        start_parser.error(str(error))
    _serve_directory(args.host, args.port, root)


if __name__ == "__main__":
    main()
