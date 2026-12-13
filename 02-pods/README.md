# 02 · Pods

🎥 **Video:** *coming soon*

## What you'll learn

- What a **Pod** is and why Kubernetes doesn't run containers directly
- How to read a Kubernetes **YAML manifest**
- How to create, list, inspect, open a shell in, view logs for and delete Pods
- How to **debug** a Pod that won't start
- Why Pods on their own **don't heal themselves** (and what does)

**Time:** about 30 minutes · **Prerequisites:** [01 · What is Kubernetes?](../01-what-is-kubernetes/)

---

## Concept: what is a Pod?

A **Pod** is the smallest thing you can deploy in Kubernetes. It's a wrapper around one or more
containers that:

- share the **same IP address** and network (they can reach each other on `localhost`)
- can share **storage volumes**
- are always **scheduled together** on the same node

```mermaid
flowchart LR
    subgraph Node["Worker node"]
        subgraph Pod["Pod (IP 10.244.1.5)"]
            C1[Container: nginx]
            C2[Container: helper]
            V[(Shared volume)]
            C1 --- V
            C2 --- V
        end
    end
```

> 🫛 **Analogy:** A Pod is a pea pod and the containers are the peas. They grow together, live
> together and are thrown away together.

Most of the time a Pod has **one container**. You'll use more than one only when containers are tightly coupled,
for example an app plus a helper that ships its logs.

## Reading a manifest

Open [`pod.yaml`](pod.yaml). Every Kubernetes object has the same four top-level fields:

| Field | Meaning |
|-------|---------|
| `apiVersion` | Which version of the API this object type belongs to (`v1` for Pods) |
| `kind` | What type of object it is (`Pod`, `Deployment`, `Service`...) |
| `metadata` | Its name, labels and namespace: *who it is* |
| `spec` | The **desired state**: *what you want* |

---

## Hands-on

### 1. Create a Pod the quick way (imperative)

```bash
kubectl run quick-pod --image=nginx:1.29
kubectl get pods
```

Expected output:

```
NAME        READY   STATUS    RESTARTS   AGE
quick-pod   1/1     Running   0          10s
```

> If STATUS shows `ContainerCreating`, wait a few seconds. Kubernetes is pulling the image.

This works, but it isn't repeatable and it isn't saved anywhere. **From now on we use YAML files.**

```bash
kubectl delete pod quick-pod
```

### 2. Create a Pod from YAML (declarative)

```bash
kubectl apply -f 02-pods/pod.yaml
kubectl get pods -o wide
```

Expected output (your IP and node may differ):

```
NAME           READY   STATUS    RESTARTS   AGE   IP           NODE
my-first-pod   1/1     Running   0          15s   10.244.1.2   k8s-course-worker
```

Notice that the **scheduler** placed the Pod on one of your worker nodes.

### 3. Inspect it

```bash
# Full details plus the events at the bottom (your #1 debugging command)
kubectl describe pod my-first-pod

# The whole object as Kubernetes stores it, including the status Kubernetes adds
kubectl get pod my-first-pod -o yaml

# Filter Pods by label
kubectl get pods -l app=web --show-labels
```

### 4. Reach the app

Pods have an IP address *inside* the cluster. To reach one from your laptop, forward a port:

```bash
kubectl port-forward pod/my-first-pod 8080:80
```

Open <http://localhost:8080> in your Windows browser and you'll see the **"Welcome to nginx!"** page.
Press `Ctrl+C` to stop the port-forward.

> 💡 Port-forwarding is for testing only. In lesson 04 (Services) you'll learn the proper way.

### 5. Logs and shell access

```bash
# See what the container has printed (nginx access logs)
kubectl logs my-first-pod

# Follow the logs live (Ctrl+C to stop)
kubectl logs -f my-first-pod

# Open a shell inside the container
kubectl exec -it my-first-pod -- bash
```

Inside the container, try:

```bash
hostname          # it's the Pod's name
cat /etc/os-release
exit
```

### 6. Multi-container Pod

```bash
kubectl apply -f 02-pods/multi-container-pod.yaml
kubectl get pod two-containers
```

`READY` shows `2/2`, which means two containers are running in one Pod. Test it:

```bash
kubectl port-forward pod/two-containers 8081:80
```

Open <http://localhost:8081> and refresh every few seconds. The **writer** container updates the page and the
**web** container serves it, through a shared volume.

Logs and exec now need `-c` to pick a container:

```bash
kubectl logs two-containers -c writer
kubectl exec -it two-containers -c web -- cat /usr/share/nginx/html/index.html
```

### 7. Debug a broken Pod 🔍

```bash
kubectl apply -f 02-pods/broken-pod.yaml
kubectl get pods
```

```
NAME         READY   STATUS             RESTARTS   AGE
broken-pod   0/1     ImagePullBackOff   0          30s
```

Find out why:

```bash
kubectl describe pod broken-pod      # scroll to the Events section at the bottom
kubectl get events --sort-by=.lastTimestamp
```

You'll see something like `Failed to pull image "nginx:9.99-does-not-exist" ... not found`.
The image tag doesn't exist. **Always read the Events first.**

> 🧠 **The debugging habit:** `kubectl get` → `kubectl describe` → `kubectl logs`. That order solves most problems.

### 8. Pods don't heal themselves

```bash
kubectl delete pod my-first-pod
kubectl get pods
```

It's gone and **nothing brings it back**. A Pod you create by hand has no controller watching it.
That's why in real life you almost never create bare Pods. In the next lesson,
**Deployments** will keep your Pods running for you.

---

## Exercises

Try these yourself before you look at [`solutions/`](solutions/).

1. **Write your own Pod.** Create `my-pod.yaml` that runs `httpd:2.4` (the Apache web server), named
   `apache`, with labels `app: apache` and `tier: frontend`. Apply it and check it's Running.
2. **Find the node.** Which node is your `apache` Pod running on? Give the command you used.
3. **Fix the broken Pod.** Change `broken-pod.yaml` so that it runs, and apply it again.
   *(Hint: you can't change the image of a failing Pod in place. Delete it and apply it again.)*
4. **Labels.** List only the Pods that have the label `lesson=02`.
5. **Explore.** Use `kubectl explain pod.spec.containers` to find the field that sets the container's
   working directory.

[See the solutions →](solutions/)

## Clean up

```bash
kubectl delete -f 02-pods/ --ignore-not-found
kubectl delete pod apache --ignore-not-found
```

## Common problems

| STATUS | Usual cause | Fix |
|--------|-------------|-----|
| `ImagePullBackOff` / `ErrImagePull` | Wrong image name or tag, or a private registry | Check the image name, then `kubectl describe pod` |
| `CrashLoopBackOff` | The container starts and then exits or crashes | Read `kubectl logs <pod> --previous` |
| `Pending` | No node has enough resources | Look at the Events in `kubectl describe pod` |
| `ContainerCreating` for a long time | The image is still downloading | Wait, or check the Events |

More help: [troubleshooting.md](../troubleshooting.md)

---

**Next lesson → [03 · Deployments & ReplicaSets](../03-deployments/)**
