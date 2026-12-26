"""Loopback-only fixture server for isolated synthetic browser checks."""
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

import cv2

from data import audit
from data.generate import encode
from data.seal import freeze
from ml import browser, parent, rows, row_geometry

APP = browser.APP
FILES = ["review.html", "review.css", "claim.mjs", "review.mjs", "fallback.mjs", "rows.mjs"]
SCHEMA = Path("schemas/v1/page.schema.json")


def stress():
    path = parent.SOURCE / "manifest.json"
    if parent.digest(path) != audit.PHOTO_HASH:
        raise ValueError("Unexpected camera manifest")
    groups = set()
    for item in json.loads(path.read_bytes())["records"]:
        group = item["family"], item["level"]
        if (item["split"] == "train" and item["family"] in ("lotus", "cedar")
                and item["level"] in ("mild", "moderate", "severe")
                and item["review_required"] and group not in groups):
            groups.add(group)
            yield item
    if len(groups) != 6:
        raise ValueError("Incomplete stress fixtures")


def prepare(records, train, auto=True):
    jobs, lookup = parent.requests(records)
    sources, tasks, claims = {}, [], []
    for key, (pid, kind, name) in jobs.items():
        path = parent.SOURCE / name
        sha = parent.digest(path)
        if key != kind+"-"+sha or pid in sources:
            raise ValueError("Image mismatch or ambiguous route")
        sources[pid] = path
        tasks.append(dict(id=pid, sha=sha, type=kind))
    for record in records:
        claim = record["claim"]
        pages = [{k:p[k] for k in ("page_id","file_id","page_number")} for p in claim["pages"]]
        claims.append(dict(id=claim["claim_id"], pages=pages))
    if train and auto:
        for item in stress():
            path = parent.SOURCE / item["path"]
            if parent.digest(path) != item["sha256"]:
                raise ValueError("Changed stress image")
            pid = "camera-"+item["sha256"]
            sources[pid] = path
            tasks.append(dict(id=pid, sha=item["sha256"], level=item["level"]))
    aliases = {pid:jobs[key][0] for (mode,pid),key in lookup.items() if mode=="routed"}
    return dict(claims=claims, jobs=tasks, aliases=aliases, auto=auto), sources


def archive(job, path, train):
    pid = job["id"]
    def load(folder):
        r = json.loads((folder/(pid+".json")).read_bytes())
        if (r["id"],r["sha"]) != (pid,job["sha"]):
            raise ValueError("Archive mismatch")
        return r
    raw = load(rows.TRAIN if train else browser.RUN)
    view = dict(text=raw["text"])
    if job["type"] == "bill":
        boxes = load(row_geometry.TRAIN if train else rows.OUT/"boxes")
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        view.update(gray=base64.b64encode(gray).decode(),
                    tsv=boxes["tsv"] if boxes["text"] == raw["text"] else None)
    return encode(view)


def serve(plan, sources, train, output):
    files = browser.assets()
    script = files.pop("/compare.mjs").read_text(encoding="utf8")
    clean = "export "+script[script.index("async function clean"):script.index("async function post")]
    files.update({"/"+name:APP/name for name in FILES})
    files.update({"/":APP/"review.html","/schema":SCHEMA})
    jobs = {j["id"]:j for j in plan["jobs"]}
    pending = set(jobs)
    endings = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, body, mime="application/json"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; "
                             "img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass  # A newly selected page supersedes the old image.

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_error(403)
            if self.path in files:
                p = files[self.path]
                mime = {".html":"text/html; charset=utf-8",".css":"text/css",".js":"text/javascript",
                        ".mjs":"text/javascript",".json":"application/json"}.get(p.suffix,"application/octet-stream")
                return self.reply(p.read_bytes(),mime)
            if self.path == "/clean.mjs":
                return self.reply(clean.encode(),"text/javascript")
            if self.path == "/plan":
                return self.reply(encode(plan))
            if self.path.startswith("/image/") and self.path[7:] in sources:
                return self.reply(sources[self.path[7:]].read_bytes(),"image/jpeg")
            if plan["auto"] and self.path.startswith("/archive/") and self.path[9:] in jobs:
                pid = self.path[9:]
                return self.reply(archive(jobs[pid],sources[pid],train))
            self.send_error(404)

        def do_POST(self):
            if (not plan["auto"] or self.path!="/result" or self.headers.get("Host")!=host
                    or self.headers.get("Origin")!=origin):
                return self.send_error(403)
            try:
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if "fatal" in data:
                    endings.append(data["fatal"])
                elif "decisions" in data and not pending:
                    freeze(output/"session.json",encode(data))
                    endings.append(None)
                else:
                    pid = data["id"]
                    pending.remove(pid)
                    freeze(output/(pid+".json"),encode(data["output"]))
                    if len(pending)%25==0:
                        print(len(pending),"remaining",flush=True)
                self.reply(b"{}")
            except Exception as exc:
                endings.append(str(exc))
                self.send_error(400)

    with HTTPServer(("127.0.0.1",0),Handler) as server:
        host = f"127.0.0.1:{server.server_port}"
        origin = "http://"+host
        if not plan["auto"]:
            print(origin,flush=True)
            server.serve_forever()
        server.timeout = 2
        with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            proc = subprocess.Popen([str(browser.CHROME),"--headless=new","--disable-background-networking",
                "--no-first-run","--disable-sync","--disable-extensions","--user-data-dir="+temp,
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",origin],stderr=subprocess.DEVNULL)
            try:
                last = monotonic()
                while not endings:
                    n = len(pending)
                    server.handle_request()
                    if n != len(pending):
                        last = monotonic()
                    if proc.poll() is not None or monotonic()-last>100:
                        raise RuntimeError("Chrome exited or stalled")
                if endings[0] is not None:
                    raise RuntimeError(endings[0])
            finally:
                proc.terminate()
                proc.wait(timeout=15)
