# 00 · Setup: Your Kubernetes Lab on Windows

🎥 **Video:** *coming soon*

## What you'll learn

- Install **WSL2** so you have a Linux terminal on Windows
- Install **Docker Desktop** and connect it to WSL2
- Install **kubectl** (the Kubernetes command-line tool) and **kind** (Kubernetes in Docker)
- Create a 3-node Kubernetes cluster on your laptop and check that it works

**Time:** about 30 minutes · **Prerequisites:** Windows 10 (version 2004 or later) or Windows 11

---

## How the pieces fit together

```mermaid
flowchart LR
    subgraph Windows
        DD[Docker Desktop]
        subgraph WSL2["WSL2 (Ubuntu)"]
            K[kubectl]
            KIND[kind]
        end
    end
    KIND -- creates containers --> DD
    DD --> CP[kind control-plane]
    DD --> W1[kind worker]
    DD --> W2[kind worker]
    K -- talks to the API --> CP
```

- **kind** runs each Kubernetes *node* as a Docker container. That's why it's fast and easy to delete.
- **kubectl** is how you talk to the cluster. Almost everything in this course is a `kubectl` command.
- You type all commands in the **Ubuntu (WSL) terminal**, not in PowerShell. The only exception is Step 1.

---

## Step 1: Install WSL2 and Ubuntu

Open **PowerShell as Administrator** and run:

```powershell
wsl --install
```

Restart your PC when asked. When it starts up again, Ubuntu opens and asks you to create a
**username and password**. Remember the password, because you'll need it for `sudo`.

Check that you're on WSL **version 2** (in PowerShell):

```powershell
wsl -l -v
```

Expected output:

```
  NAME      STATE           VERSION
* Ubuntu    Running         2
```

> ⚠️ If VERSION shows `1`, run `wsl --set-version Ubuntu 2`.

## Step 2: Install Docker Desktop

1. Download and install Docker Desktop from <https://www.docker.com/products/docker-desktop/>.
2. Open Docker Desktop, then go to **Settings → General** and make sure **"Use the WSL 2 based engine"** is ticked.
3. Go to **Settings → Resources → WSL Integration** and turn on integration for **Ubuntu**.
4. Click **Apply & restart**.

Now open the **Ubuntu** terminal and check:

```bash
docker version
docker run --rm hello-world
```

You should see `Hello from Docker!`.

> ⚠️ `docker: command not found` in Ubuntu means WSL integration isn't on. Go back to step 3.

## Step 3: Install kubectl

In the Ubuntu terminal:

```bash
# Download the latest stable kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Install it
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
rm kubectl

# Check
kubectl version --client
```

**Optional but recommended:** turn on tab-completion and a short alias:

```bash
echo 'source <(kubectl completion bash)' >> ~/.bashrc
echo 'alias k=kubectl' >> ~/.bashrc
echo 'complete -o default -F __start_kubectl k' >> ~/.bashrc
source ~/.bashrc
```

Now you can type `k get po<TAB>` instead of `kubectl get pods`.

## Step 4: Install kind

```bash
curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind

kind version
```

Expected output (the Go version may differ):

```
kind v0.33.0 go1.26.7 linux/amd64
```

## Step 5: Check your setup

From the root of this repo:

```bash
./00-setup/verify-setup.sh
```

Every line should show ✅. Fix anything marked ❌ before you continue.

## Step 6: Create the course cluster

We use one cluster for the whole course: **1 control-plane node and 2 worker nodes**.
The settings are in [`kind-config.yaml`](kind-config.yaml).

```bash
kind create cluster --config 00-setup/kind-config.yaml
```

The first run downloads the node image (about 1 GB), so it can take a few minutes. Expected output:

```
Creating cluster "k8s-course" ...
 ✓ Ensuring node image (kindest/node:v1.37.0) 🖼
 ✓ Preparing nodes 📦 📦 📦
 ✓ Writing configuration 📜
 ✓ Starting control-plane 🕹️
 ✓ Installing CNI 🔌
 ✓ Installing StorageClass 💾
 ✓ Joining worker nodes 🚜
Set kubectl context to "kind-k8s-course"
```

## Step 7: Say hello to your cluster

```bash
kubectl cluster-info
kubectl get nodes
```

Expected output:

```
NAME                       STATUS   ROLES           AGE   VERSION
k8s-course-control-plane   Ready    control-plane   60s   v1.37.0
k8s-course-worker          Ready    <none>          40s   v1.37.0
k8s-course-worker2         Ready    <none>          40s   v1.37.0
```

🎉 **You have a working Kubernetes cluster.** In Docker Desktop you'll see three containers.
Each one is a Kubernetes node.

```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
```

---

## Exercises

1. Run `kubectl get pods -A`. These are the pods that Kubernetes itself runs. Which namespace are they in?
2. Run `kubectl get nodes -o wide`. What IP address does each node have?
3. Delete the cluster (`kind delete cluster --name k8s-course`) and create it again. How long did it take the second time, and why was it faster?

## Clean up and daily use

You don't need to delete the cluster between lessons. Useful commands:

```bash
kind get clusters                          # list clusters
kind delete cluster --name k8s-course      # delete the course cluster
kind create cluster --config 00-setup/kind-config.yaml   # create it again
```

> 💡 kind clusters don't always survive a laptop restart cleanly. If `kubectl get nodes` hangs
> after a reboot, delete the cluster and create it again. It only takes about a minute.

## Common problems

| Problem | Fix |
|---------|-----|
| `Cannot connect to the Docker daemon` | Start Docker Desktop and wait for it to say "Engine running" |
| `docker: command not found` in Ubuntu | Docker Desktop → Settings → Resources → WSL Integration → turn on Ubuntu |
| `kind create cluster` hangs or fails | Give Docker more memory, or restart Docker Desktop and try again |
| `The connection to the server localhost:8080 was refused` | No cluster or context. Run `kind get clusters`, and create the cluster if it isn't listed |
| Port 80 or 443 already in use | Stop whatever is using it (IIS, Skype, another web server), or remove those `extraPortMappings` from `kind-config.yaml` until lesson 09 |

More help: [troubleshooting.md](../troubleshooting.md)

---

**Next lesson → [01 · What is Kubernetes?](../01-what-is-kubernetes/)**
