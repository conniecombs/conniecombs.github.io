"""Preview the four sibling archives on this computer only. Run with Python 3.10+."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = "conniecombs.github.io"
SITES = {HOME: "", "DarkSouls": "ds", "Bloodborne": "bb", "EldenRing": "er"}
COMMON = ("app.js", "media.js", "reader.js", "styles.css", "reader.css")
DATA = ("story", "characters", "endings", "world", "items", "dialogue", "xref")
GALLERIES = {
    "ds": ("ds-1", "ds-3", "ds2-0", "ds2-2", "ds3-0", "ds3-3"),
    "bb": ("bb-0", "bb-1", "bb-3", "bb-7"),
    "er": ("er-0", "er-4", "er-7", "dlc-0", "dlc-4", "dlc-6"),
}
MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".jpg": "image/jpeg",
}


def public_files(root):
    """Resolve known URLs to named files without accepting request paths as filenames."""
    files = {}
    for folder, prefix in SITES.items():
        site = root / folder
        files[f"/{folder}/"] = files[f"/{folder}/index.html"] = site / "index.html"
        names = list(COMMON)
        if prefix:
            names += [f"data/{prefix}_{part}.js" for part in DATA]
        else:
            names.append("portal_index.js")
        for key in ([prefix] if prefix else GALLERIES):
            names += [f"gallery/{name}.jpg" for name in GALLERIES[key]]
        for name in names:
            files[f"/{folder}/assets/{name}"] = site / "assets" / name
    return files


class Preview(BaseHTTPRequestHandler):
    server_version = "ArchivePreview"
    sys_version = ""

    def log_message(self, fmt, *args):
        # A background preview has no console. Never block serving on a full log pipe.
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        super().end_headers()

    def do_GET(self):
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if port == 80:
            hosts.update(("127.0.0.1", "localhost"))
        if self.headers.get("Host", "").lower() not in hosts:
            self.send_error(400)
            return
        key = self.path.partition("?")[0]
        if key == "/" or key[1:] in SITES:
            self.send_response(302)
            self.send_header("Location", f"/{HOME}/" if key == "/" else key + "/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        file = self.server.files.get(key)
        try:
            if file is None:
                self.send_error(404)
                return
            if hasattr(self.server, "snapshot"):
                content = self.server.snapshot[file]
            else:
                if file.resolve(strict=True) != file or not file.is_file():
                    self.send_error(404)
                    return
                content = file.read_bytes()
        except (OSError, RuntimeError):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", MIME[file.suffix])
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if self.command == "GET":
            try:
                self.wfile.write(content)
            except ConnectionError:
                pass  # The reader navigated away.

    do_HEAD = do_GET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=65191, help="Local port, or 0 for a free port.")
    parser.add_argument("--snapshot", action="store_true", help="Read public assets once at launch for slower network drives.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    with ThreadingHTTPServer(("127.0.0.1", args.port), Preview) as server:
        server.files = public_files(root)
        if args.snapshot:
            server.snapshot = {}
            for file in set(server.files.values()):
                if file.resolve(strict=True) != file or not file.is_file():
                    raise ValueError(f"Unexpected file path {file}")
                server.snapshot[file] = file.read_bytes()
        print(f"Open http://127.0.0.1:{server.server_port}/   Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
