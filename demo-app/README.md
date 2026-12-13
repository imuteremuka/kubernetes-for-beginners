# k8s-demo-app

The small web app we deploy throughout the course. It's built to make Kubernetes behaviour
**visible**: every refresh shows which Pod and node answered, the background colour changes with each version,
and buttons let you crash it, fail its health checks or load its CPU on purpose.

You don't need to read or change the code to follow the course. It's here so you can see that there's
no magic involved.

## Ready-made images

Pull them straight into the cluster. You don't need to build anything:

| Image | Colour | Used for |
|-------|--------|----------|
| `ghcr.io/imuteremuka/k8s-demo-app:1.0` | 🔵 blue | First deployment |
| `ghcr.io/imuteremuka/k8s-demo-app:2.0` | 🟢 green | Rolling update (lesson 03) |
| `ghcr.io/imuteremuka/k8s-demo-app:3.0-broken` | 🔴 crashes on start | Practising a rollback (lesson 03) |

## What it shows

| Feature | Lesson |
|---------|--------|
| Version + colour on the page | 03 · Deployments: watch a rolling update happen |
| Pod name and node name | 04 · Services: refresh to see traffic spread across Pods |
| `APP_MESSAGE` and a masked `APP_SECRET` | 05 · ConfigMaps & Secrets |
| Namespace name | 06 · Namespaces |
| Visit counter saved in `/data`, or shared in Redis | 07 · Volumes: without a volume the count resets when the Pod restarts. With Redis, every replica shares one count |
| A Pod that runs a backup job | 08 · Jobs & CronJobs |
| Same app on `/` behind an Ingress | 09 · Ingress |
| `/healthz` and `/readyz`, `STARTUP_DELAY` | 10 · Health checks |
| 🔥 CPU load button | 11 · Autoscaling: watch the HPA add Pods |
| Runs as a non-root user on port 8080 | 12 · Security |

## Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/` | The web page (adds 1 to the visit counter) |
| GET | `/api/info` | The same information as JSON, handy with `curl` |
| GET | `/healthz` | Liveness check: `200` when healthy, `500` once broken or still starting |
| GET | `/readyz` | Readiness check: `200` when ready, `503` when not ready or still starting |
| POST | `/api/crash` | The process exits with code 1, so Kubernetes restarts it |
| POST | `/api/break-health` | `/healthz` starts returning 500, so the liveness probe restarts the container |
| POST | `/api/toggle-ready` | Switches readiness on/off, so the Pod is removed from or added back to its Service |
| POST | `/api/load?seconds=60` | Uses 100% of one CPU core for N seconds (max 300) |

From inside the cluster you can use `curl`:

```bash
curl -X POST http://<service>/api/crash
```

## Settings (environment variables)

| Variable | Default | Meaning |
|----------|---------|---------|
| `PORT` | `8080` | Port to listen on |
| `APP_VERSION` | set at build time | Version shown on the page |
| `APP_COLOR` | set at build time | Any CSS colour: `blue`, `green`, `#ff8800`... |
| `APP_MESSAGE` | `Hello from Kubernetes!` | The heading on the page |
| `APP_SECRET` | *(empty)* | Shown only masked, e.g. `********t123` |
| `DATA_DIR` | `/data` | Where `visits.txt` is saved |
| `REDIS_HOST` | *(empty)* | If set, the visit counter is kept in Redis and shared by every replica |
| `REDIS_PORT` | `6379` | Redis port |
| `STARTUP_DELAY` | `0` | Seconds before health checks pass (shows why startup probes exist) |
| `FAIL_ON_START` | `false` | `true` makes the app exit straight away (the `3.0-broken` image) |
| `POD_NAME`, `POD_NAMESPACE`, `NODE_NAME` | hostname / `unknown` | Filled in by Kubernetes through the downward API |

## Run it locally

With Python 3 (no packages needed):

```bash
DATA_DIR=/tmp python3 demo-app/app.py
# open http://localhost:8080
```

With Docker:

```bash
docker build -t k8s-demo-app:dev demo-app/
docker run --rm -p 8080:8080 k8s-demo-app:dev
```

Load your own build into the kind cluster without pushing it to a registry:

```bash
kind load docker-image k8s-demo-app:dev --name k8s-course
```

## How the images are published

[`.github/workflows/demo-app-image.yaml`](../.github/workflows/demo-app-image.yaml) builds all three
images for `amd64` and `arm64` and pushes them to GitHub Container Registry whenever `demo-app/`
changes on `main`.

> ⚠️ This app is for learning. The crash and CPU buttons have no authentication, so never expose it to the internet.
