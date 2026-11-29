#!/usr/bin/env python3
"""Native (no Docker, no pip) Blender modelling service for the box desktop.

Binds 127.0.0.1 only. No external 3D API, no arbitrary code, no credentials.
Endpoints: GET /health, POST /generate, GET /job/<id>, GET /files/<id>/<name>.
"""
import json
import os
import re
import subprocess
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

ROOT = os.environ.get("THREE_D_ROOT", "/workspace/3d-native")
GENERATOR = os.path.join(ROOT, "scripts", "generate_model.py")
JOBS = os.path.join(ROOT, "jobs")
PORT = int(os.environ.get("THREE_D_PORT", "8765"))
BIND = os.environ.get("THREE_D_BIND", "127.0.0.1")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
FILE_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
LOCK = threading.Lock()


def blender_bin():
    return os.environ.get("BLENDER_BIN", "/usr/bin/blender")


def version():
    try:
        p = subprocess.run([blender_bin(), "-b", "--factory-startup", "--python-expr",
                            "import bpy;print(bpy.app.version_string)"],
                           capture_output=True, text=True, timeout=60)
        for line in reversed((p.stdout or "").splitlines()):
            line = line.strip()
            if line and not line.lower().startswith("blender quit"):
                return line
        return "unknown"
    except Exception as exc:
        return "error: %s" % exc


def send_json(h, obj, code=200):
    body = json.dumps(obj, indent=2, ensure_ascii=False).encode()
    h.send_response(code)
    h.send_header("Content-Type", "application/json; charset=utf-8")
    h.send_header("Content-Length", str(len(body)))
    h.end_headers()
    h.wfile.write(body)


def fail(h, code, message):
    send_json(h, {"ok": False, "error": message}, code)


class Handler(BaseHTTPRequestHandler):
    server_version = "SelfHostedBlender/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def do_GET(self):
        parts = [unquote(p) for p in urlparse(self.path).path.split("/") if p]
        if parts == ["health"]:
            return send_json(self, {"ok": True, "service": "self-hosted-3d",
                                    "blender": version(), "bind": BIND,
                                    "port": PORT, "external_3d_apis": False})
        if len(parts) == 2 and parts[0] == "job":
            if not ID_RE.match(parts[1]):
                return fail(self, 400, "bad job id")
            mp = os.path.join(JOBS, parts[1], "out", "selfbuilt_emblem.manifest.json")
            if not os.path.isfile(mp):
                return fail(self, 404, "unknown job")
            with open(mp, encoding="utf-8") as fh:
                return send_json(self, json.load(fh))
        if len(parts) == 3 and parts[0] == "files":
            if not ID_RE.match(parts[1]) or not FILE_RE.match(parts[2]):
                return fail(self, 400, "bad file path")
            fp = os.path.join(JOBS, parts[1], "out", parts[2])
            if not os.path.isfile(fp):
                return fail(self, 404, "file not found")
            with open(fp, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        fail(self, 404, "not found")

    def do_POST(self):
        if urlparse(self.path).path != "/generate":
            return fail(self, 404, "not found")
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return fail(self, 400, "bad Content-Length")
        if not 0 < n <= 65536:
            return fail(self, 400, "bad body size")
        try:
            spec = json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return fail(self, 400, "invalid JSON")
        if not isinstance(spec, dict):
            return fail(self, 400, "body must be an object")
        if set(spec) - {"id", "note"}:
            return fail(self, 400, "only id/note allowed; no code or external URLs")
        job_id = str(spec.get("id") or uuid.uuid4().hex[:12])
        if not ID_RE.match(job_id):
            return fail(self, 400, "bad job id")
        job_dir = os.path.join(JOBS, job_id)
        out = os.path.join(job_dir, "out")
        os.makedirs(out, exist_ok=True)
        with LOCK:
            proc = subprocess.run(
                [blender_bin(), "-b", "--factory-startup", "-P", GENERATOR, "--", out],
                capture_output=True, text=True, timeout=300, cwd=ROOT)
        if proc.returncode != 0:
            return fail(self, 500, "blender failed: %s" % proc.stderr[-600:])
        mp = os.path.join(out, "selfbuilt_emblem.manifest.json")
        if not os.path.isfile(mp):
            return fail(self, 500, "no manifest produced")
        with open(mp, encoding="utf-8") as fh:
            manifest = json.load(fh)
        manifest["id"] = job_id
        with open(mp, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2, ensure_ascii=False)
        send_json(self, manifest)


def main():
    os.makedirs(JOBS, exist_ok=True)
    if not os.path.isfile(GENERATOR):
        print("missing generator: %s" % GENERATOR, file=sys.stderr)
        return 2
    httpd = ThreadingHTTPServer((BIND, PORT), Handler)
    print("self-hosted-3d on http://%s:%d (blender %s)" %
          (BIND, PORT, version()), flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
