# Troubleshooting

## The 3-step debugging habit

Whenever something isn't working, run these in order:

```bash
kubectl get pods                     # 1. What is the STATUS?
kubectl describe pod <name>          # 2. Read the Events at the bottom
kubectl logs <name> [--previous]     # 3. What did the app itself say?
```

## Pod status guide

| STATUS | What it means | What to check |
|--------|---------------|---------------|
| `Pending` | Not scheduled onto a node yet | `describe`: not enough CPU/memory, or no node matches |
| `ContainerCreating` | Image downloading or volume mounting | Wait, then check `describe` Events |
| `ImagePullBackOff` / `ErrImagePull` | Can't download the image | Typo in the image name or tag, the image is private, or no internet |
| `CrashLoopBackOff` | Container keeps starting and crashing | `kubectl logs <pod> --previous` |
| `Error` / `Completed` | Container exited (with an error, or normally) | Logs. Some images just run and exit |
| `OOMKilled` | Ran out of memory | Raise the memory limit (lesson 11) |
| `Running` but `0/1` READY | Readiness probe failing | `describe` → probe failures (lesson 10) |
| `Terminating` for ever | Stuck deleting | `kubectl delete pod <name> --grace-period=0 --force` (last resort) |

## Setup and cluster problems (Windows / WSL2 / kind)

### `Cannot connect to the Docker daemon`
Docker Desktop isn't running. Start it and wait for **Engine running**.

### `docker: command not found` inside Ubuntu
Docker Desktop → **Settings → Resources → WSL Integration** → turn on **Ubuntu** → Apply & restart.

### `The connection to the server localhost:8080 was refused`
kubectl has no cluster configured. Check:

```bash
kind get clusters
kubectl config get-contexts
kubectl config use-context kind-k8s-course
```

If no cluster is listed, create it: `kind create cluster --config 00-setup/kind-config.yaml`.

### Cluster broken after a reboot
kind clusters don't always survive a restart. The quickest fix:

```bash
kind delete cluster --name k8s-course
kind create cluster --config 00-setup/kind-config.yaml
```

### `kind create cluster` fails with "port is already allocated"
Something on Windows is already using port 80, 443 or 30080. Find what it is (PowerShell as Administrator):

```powershell
netstat -ano | findstr :80
```

Stop that program, or remove its port from `extraPortMappings` in `00-setup/kind-config.yaml` for now.

### Everything is slow / pods stuck `Pending`
WSL2 may not have enough memory. Create `C:\Users\<you>\.wslconfig`:

```ini
[wsl2]
memory=6GB
processors=4
```

Then in PowerShell run `wsl --shutdown` and start Docker Desktop again.

### `kubectl port-forward` works but the browser shows nothing
Use `http://localhost:<port>`, not the Pod's IP address. Pod IPs only work *inside* the cluster.

## Still stuck?

[Open an issue](https://github.com/imuteremuka/kubernetes-for-beginners/issues) and include:

- the lesson number
- the exact command you ran
- the full output of `kubectl describe pod <name>`
