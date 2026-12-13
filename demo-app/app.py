"""
k8s-demo-app - the small web app used throughout the Kubernetes for Beginners course.

It has no dependencies (Python standard library only) and is built to make Kubernetes
behaviour VISIBLE on camera:

  * version + colour      -> see rolling updates and rollbacks       (lesson 03)
  * pod / node name       -> see load balancing across pods          (lesson 04)
  * APP_MESSAGE, secret   -> config from ConfigMaps and Secrets      (lesson 05)
  * visit counter         -> data that survives restarts (PVC/Redis) (lesson 07)
  * /healthz, /readyz     -> liveness and readiness probes           (lesson 10)
  * crash / CPU load      -> self-healing and autoscaling            (lessons 03, 11)

Settings (all environment variables, all optional):
  PORT            port to listen on                       (default 8080)
  APP_VERSION     version shown on the page               (set at image build time)
  APP_COLOR       page colour, e.g. blue / green / #ff8800 (set at image build time)
  APP_MESSAGE     greeting shown on the page              (default "Hello from Kubernetes!")
  APP_SECRET      a secret value - only shown masked
  DATA_DIR        where the visit counter is saved        (default /data)
  REDIS_HOST      if set, the counter is shared in Redis  (lesson 07 / capstone)
  REDIS_PORT      Redis port                              (default 6379)
  STARTUP_DELAY   seconds to wait before becoming healthy (default 0)
  FAIL_ON_START   "true" = exit immediately (used by the broken 3.0 image)
  POD_NAME, POD_NAMESPACE, NODE_NAME  filled in by Kubernetes (downward API)
"""

import html
import json
import os
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
VERSION = os.environ.get("APP_VERSION", "dev")
COLOR = os.environ.get("APP_COLOR", "blue")
MESSAGE = os.environ.get("APP_MESSAGE", "Hello from Kubernetes!")
SECRET = os.environ.get("APP_SECRET", "")
DATA_DIR = os.environ.get("DATA_DIR", "/data")
STARTUP_DELAY = float(os.environ.get("STARTUP_DELAY", "0"))
FAIL_ON_START = os.environ.get("FAIL_ON_START", "false").lower() == "true"
REDIS_HOST = os.environ.get("REDIS_HOST", "")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))

VISIT_NOTES = {
    "redis": "(shared in Redis)",
    "disk": "(saved to disk)",
    "memory": "(in memory - lost on restart)",
}

POD_NAME = os.environ.get("POD_NAME") or socket.gethostname()
POD_NAMESPACE = os.environ.get("POD_NAMESPACE", "unknown")
NODE_NAME = os.environ.get("NODE_NAME", "unknown")

STARTED_AT = time.time()

# Shared state, changed by the demo buttons
state = {"healthy": True, "ready": True}
lock = threading.Lock()
memory_visits = 0


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def masked(value):
    if not value:
        return "not set"
    return "*" * 8 + value[-4:] if len(value) > 4 else "*" * 8


def redis_incr(key="visits"):
    """Minimal Redis INCR over a plain socket (RESP protocol) - no extra libraries needed."""
    cmd = f"*2\r\n$4\r\nINCR\r\n${len(key)}\r\n{key}\r\n".encode()
    with socket.create_connection((REDIS_HOST, REDIS_PORT), timeout=2) as s:
        s.sendall(cmd)
        reply = s.recv(64).decode()
    if not reply.startswith(":"):
        raise OSError(f"unexpected Redis reply: {reply!r}")
    return int(reply[1:].strip())


def count_visit():
    """Increase the visit counter.
    Order: Redis (if REDIS_HOST is set) -> file in DATA_DIR -> memory.
    Returns (count, where_it_was_stored)."""
    global memory_visits
    if REDIS_HOST:
        try:
            return redis_incr(), "redis"
        except OSError as e:
            log(f"⚠️  Redis unavailable ({e}) - falling back")
    path = os.path.join(DATA_DIR, "visits.txt")
    with lock:
        try:
            current = 0
            if os.path.exists(path):
                with open(path) as f:
                    current = int(f.read().strip() or 0)
            current += 1
            with open(path, "w") as f:
                f.write(str(current))
            return current, "disk"
        except (OSError, ValueError):
            memory_visits += 1
            return memory_visits, "memory"


def started():
    return time.time() - STARTED_AT >= STARTUP_DELAY


def info():
    return {
        "version": VERSION,
        "color": COLOR,
        "message": MESSAGE,
        "secret": masked(SECRET),
        "pod": POD_NAME,
        "namespace": POD_NAMESPACE,
        "node": NODE_NAME,
        "uptime_seconds": round(time.time() - STARTED_AT),
        "healthy": state["healthy"],
        "ready": state["ready"],
    }


def burn_cpu(seconds):
    end = time.time() + seconds
    while time.time() < end:
        sum(i * i for i in range(10_000))


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>k8s demo app v{version}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 0; min-height: 100vh;
         display: flex; align-items: center; justify-content: center;
         background: {color}; color: #fff; }}
  .card {{ background: rgba(0,0,0,.35); padding: 2rem 2.5rem; border-radius: 16px;
          max-width: 560px; width: 90%; }}
  h1 {{ margin: 0 0 .25rem; font-size: 2rem; }}
  .version {{ font-size: 1.1rem; opacity: .9; margin-bottom: 1.5rem; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 1.5rem; }}
  td {{ padding: .35rem 0; border-bottom: 1px solid rgba(255,255,255,.2); }}
  td:first-child {{ opacity: .75; width: 40%; }}
  code {{ font-size: 1rem; }}
  button {{ font-size: .95rem; padding: .5rem .8rem; margin: .2rem .2rem 0 0; border: 0;
           border-radius: 8px; cursor: pointer; }}
  .note {{ font-size: .8rem; opacity: .7; margin-top: 1rem; }}
</style>
</head>
<body>
<div class="card">
  <h1>{message}</h1>
  <div class="version">Version <strong>{version}</strong></div>
  <table>
    <tr><td>Pod</td><td><code>{pod}</code></td></tr>
    <tr><td>Node</td><td><code>{node}</code></td></tr>
    <tr><td>Namespace</td><td><code>{namespace}</code></td></tr>
    <tr><td>Visits</td><td><code>{visits}</code> {visits_note}</td></tr>
    <tr><td>Secret</td><td><code>{secret}</code></td></tr>
    <tr><td>Uptime</td><td><code>{uptime}s</code></td></tr>
  </table>
  <div>
    <button onclick="act('/api/crash')">💥 Crash pod</button>
    <button onclick="act('/api/break-health')">🤒 Fail liveness</button>
    <button onclick="act('/api/toggle-ready')">🚦 Toggle readiness</button>
    <button onclick="act('/api/load?seconds=60')">🔥 CPU load 60s</button>
  </div>
  <div class="note">Refresh the page to see which pod answers. Demo app for learning only.</div>
</div>
<script>
  function act(path) {{
    fetch(path, {{ method: 'POST' }})
      .then(r => r.text()).then(t => alert(t))
      .catch(() => alert('No answer - the pod may have just crashed. Refresh in a few seconds.'));
  }}
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "k8s-demo-app"

    def send(self, code, body, content_type="text/plain; charset=utf-8"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, code, obj):
        self.send(code, json.dumps(obj, indent=2) + "\n", "application/json")

    def log_message(self, fmt, *args):
        # Keep probe requests out of the logs so `kubectl logs` stays readable
        if self.path not in ("/healthz", "/readyz"):
            log(f"{self.address_string()} {fmt % args}")

    # ---------- GET: pages and health checks ----------
    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/":
            visits, where = count_visit()
            i = info()
            page = PAGE.format(
                version=html.escape(VERSION),
                color=html.escape(COLOR),
                message=html.escape(MESSAGE),
                pod=html.escape(i["pod"]),
                node=html.escape(i["node"]),
                namespace=html.escape(i["namespace"]),
                visits=visits,
                visits_note=VISIT_NOTES[where],
                secret=html.escape(i["secret"]),
                uptime=i["uptime_seconds"],
            )
            self.send(200, page, "text/html; charset=utf-8")

        elif path == "/api/info":
            self.send_json(200, info())

        elif path == "/healthz":  # liveness probe
            if state["healthy"] and started():
                self.send(200, "ok\n")
            else:
                self.send(500, "unhealthy\n")

        elif path == "/readyz":  # readiness probe
            if state["ready"] and started():
                self.send(200, "ready\n")
            else:
                self.send(503, "not ready\n")

        else:
            self.send(404, "not found\n")

    # ---------- POST: demo actions ----------
    def do_POST(self):
        path = self.path.split("?")[0]

        if path == "/api/crash":
            log("💥 Crash requested - exiting so Kubernetes can restart me")
            self.send(200, f"Pod {POD_NAME} is crashing now. Kubernetes will restart it.\n")
            threading.Timer(0.5, lambda: os._exit(1)).start()

        elif path == "/api/break-health":
            state["healthy"] = False
            log("🤒 Liveness will now fail - the kubelet should restart this container")
            self.send(200, f"Pod {POD_NAME}: /healthz now returns 500. Watch the RESTARTS column.\n")

        elif path == "/api/toggle-ready":
            state["ready"] = not state["ready"]
            log(f"🚦 Readiness set to {state['ready']}")
            word = "READY (receiving traffic)" if state["ready"] else "NOT READY (removed from the Service)"
            self.send(200, f"Pod {POD_NAME} is now {word}.\n")

        elif path == "/api/load":
            seconds = 60
            if "seconds=" in self.path:
                try:
                    seconds = max(1, min(300, int(self.path.split("seconds=")[1].split("&")[0])))
                except ValueError:
                    pass
            log(f"🔥 Burning CPU for {seconds}s")
            threading.Thread(target=burn_cpu, args=(seconds,), daemon=True).start()
            self.send(200, f"Pod {POD_NAME} is burning CPU for {seconds}s. Watch: kubectl top pods\n")

        else:
            self.send(404, "not found\n")


def main():
    log(f"Starting k8s-demo-app version={VERSION} color={COLOR} pod={POD_NAME}")
    if FAIL_ON_START:
        log("❌ FAIL_ON_START=true - this version is broken on purpose. Exiting.")
        sys.exit(1)
    if STARTUP_DELAY:
        log(f"⏳ Slow start: will be healthy after {STARTUP_DELAY:.0f}s")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    log(f"Listening on port {PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
