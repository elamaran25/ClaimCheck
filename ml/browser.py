"""Local Chrome/Tesseract comparison. No external services or test inputs."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import monotonic

from data.generate import encode
from data.seal import freeze
from ml import parent, ocr_report
from ml.diagnose import SETTINGS, REPORT

APP = Path("app/probe")
CHROME = Path(os.environ["ProgramFiles"] if os.name == "nt" else "/") / "Google/Chrome/Application/chrome.exe"
RUN = Path("runs/ocr-v1")


def assets():
    modules = APP / "node_modules"
    files = [APP / "compare.mjs", APP / "extract.mjs",
             modules / "@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz"]
    files += [modules / "tesseract.js/dist" / name for name in ("tesseract.min.js", "worker.min.js")]
    files += [modules / f"tesseract.js-core/tesseract-core{suffix}-lstm.wasm.js"
              for suffix in ("", "-simd", "-relaxedsimd")]
    return {"/"+p.name: p for p in files}


def settings():
    files = [*assets().values(), APP / "package-lock.json", Path(__file__), Path("ml/scoring.py"),
             Path("ml/parent.py"), Path("ml/checks.py"), Path("ml/contracts.py"),
             Path("ml/ocr_report.py"), CHROME]
    return dict(seal=parent.SEAL_HASH, hashes={p.name: parent.digest(p) for p in files},
                language="eng", psm=6, input="original clean JPEG", timeout_ms=60000)


def training():
    manifest = parent.SEAL / "manifest.json"
    path = parent.SEAL / "train.json"
    if (parent.digest(manifest) != parent.SEAL_HASH or
            parent.digest(path) != json.loads(manifest.read_bytes())["hashes"]["train"]):
        raise ValueError("Unrecognized train split")
    return json.loads(path.read_bytes())


def browser(jobs, output):
    files = assets()
    pending = {pid: (key, kind, name) for key, (pid, kind, name) in jobs.items()}
    if len(pending) != len(jobs):
        raise ValueError("This run requires matching gold and native routes")
    failures = []
    html = b'<!doctype html><script src="/tesseract.min.js"></script><script type="module" src="/compare.mjs"></script>'

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, data, mime="application/octet-stream"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; img-src 'self' blob: data:")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_error(403)
            if self.path == "/":
                return self.reply(html, "text/html")
            if self.path == "/jobs":
                return self.reply(encode([dict(id=p, type=v[1]) for p, v in pending.items()]))
            if self.path in files:
                return self.reply(files[self.path].read_bytes(),
                                  "text/javascript" if self.path.endswith("js") else "application/octet-stream")
            if self.path.startswith("/image/") and self.path[7:] in pending:
                return self.reply((parent.SOURCE / pending[self.path[7:]][2]).read_bytes(), "image/jpeg")
            self.send_error(404)

        def do_POST(self):
            if self.path != "/result" or self.headers.get("Origin") != origin:
                return self.send_error(403)
            try:
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if "fatal" in data:
                    raise ValueError(data["fatal"])
                if "browser" in data:
                    freeze(output / "browser.json", encode(data))
                else:
                    pid = data["id"]
                    key, kind, _ = pending[pid]
                    if key != kind + "-" + data["sha"]:
                        raise ValueError("Image hash mismatch")
                    freeze(output / (pid + ".json"), encode(data))
                    del pending[pid]
                    if len(pending) % 20 == 0:
                        print(len(pending), "remaining", flush=True)
            except Exception as exc:
                failures.append(str(exc))
                return self.send_error(400)
            self.reply(b"ok")

    with HTTPServer(("127.0.0.1", 0), Handler) as server, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        server.timeout = 2
        host = f"127.0.0.1:{server.server_port}"
        origin = "http://" + host
        proc = subprocess.Popen([str(CHROME), "--headless=new", "--disable-background-networking",
                                 "--no-first-run", "--disable-sync", "--disable-extensions",
                                 "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                                 "--user-data-dir=" + temp, origin], stderr=subprocess.DEVNULL)
        try:
            last = monotonic()
            while pending and not failures:
                size = len(pending)
                server.handle_request()
                if len(pending) < size:
                    last = monotonic()
                if proc.poll() is not None or monotonic() - last > 100:
                    raise RuntimeError("Chrome exited or stopped responding")
            if failures:
                raise RuntimeError(failures)
        finally:
            proc.terminate()
            proc.wait(timeout=15)


def compare(mode):
    if (parent.digest(parent.OUT / "report.json") != REPORT or
            parent.digest(parent.OUT / "settings.json") != SETTINGS):
        raise ValueError("Parent run changed")
    records = parent.validation()
    jobs, _ = parent.requests(records)
    config = RUN / "settings.json"
    if mode == "validate":
        RUN.mkdir(parents=True, exist_ok=False)
        freeze(config, encode(settings()))
        browser(jobs, RUN)
    frozen = json.loads(config.read_bytes())
    for name, digest in frozen["hashes"].items():
        if name.endswith(".py") and parent.digest(Path("ml") / name) != digest:
            raise ValueError("Scorer changed")
    ocr_report.report(records, RUN, parent.digest(config))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["train", "validate", "replay", "practice"])
    args = parser.parse_args()
    if args.mode == "train":
        folder = Path("runs/ocr-train-final")
        folder.mkdir(parents=True, exist_ok=False)
        browser(parent.requests(training())[0], folder)
    elif args.mode == "practice":
        ocr_report.train_report(training(), [Path("runs/ocr-train-final")])
    else:
        compare(args.mode)
