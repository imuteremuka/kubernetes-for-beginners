# 03 · Deployments & ReplicaSets

🎥 **Video:** *coming soon*

## What you'll learn

- Why you (almost) never create Pods directly
- How a **Deployment**, a **ReplicaSet** and **Pods** fit together
- **Self-healing**: watch Kubernetes replace Pods you destroy
- **Scaling** up and down, the declarative way
- **Rolling updates** with zero downtime, and **rolling back** a bad release

**Time:** about 25 minutes · **Prerequisites:** [02 · Pods](../02-pods/)

---

## Concept

At the end of lesson 02 we deleted a Pod and **nothing brought it back**. A bare Pod has nobody
watching over it. A **Deployment** fixes that.

```mermaid
flowchart TB
    D["Deployment: demo-app<br/>'I want 3 replicas of image 1.0'"]
    D -->|creates and manages| RS1["ReplicaSet (revision 1)<br/>image 1.0 · keeps 3 Pods"]
    RS1 --> P1[Pod]
    RS1 --> P2[Pod]
    RS1 --> P3[Pod]
```

| Object | Its job |
|--------|---------|
| **Pod** | Runs the containers. Has no memory and nobody looking after it |
| **ReplicaSet** | Keeps **N identical Pods** running. If one disappears, it creates a new one |
| **Deployment** | Manages ReplicaSets. When you change the image it creates a **new** ReplicaSet and moves Pods across gradually. That's a **rolling update** |

> 🧑‍🍳 **Analogy:** The Deployment is the restaurant manager, the ReplicaSet is the shift
> supervisor and the Pods are the cooks. If a cook goes home sick, the supervisor calls in another.
> When the menu changes, the manager brings in a new shift (a new ReplicaSet) a few cooks at a time,
> so the kitchen never closes.

**You only ever edit the Deployment.** Kubernetes manages the ReplicaSets and Pods for you.

### How a Deployment finds its Pods: labels and selectors

```yaml
selector:
  matchLabels:
    app: demo-app        # "every Pod with app=demo-app is mine"
template:
  metadata:
    labels:
      app: demo-app      # every Pod I create gets app=demo-app
```

The selector and the template labels **must match**. This is the same reconciliation loop from lesson 01:
*count the Pods with my label, compare with `replicas`, fix the difference.*

---

## Hands-on

Open [`deployment.yaml`](deployment.yaml) and read the comments. Then open **two terminals**.

**Terminal 2:** watch everything live (leave this running for the whole lesson):

```bash
watch -n 1 kubectl get deploy,rs,pods -l app=demo-app
```

> 💡 `watch` re-runs the command every second. It shows `No resources found` until step 1. Press `Ctrl+C` to exit.

### 1. Create the Deployment

**Terminal 1:**

```bash
kubectl apply -f 03-deployments/deployment.yaml
kubectl get deploy,rs,pods -l app=demo-app
```

Expected output (names will differ):

```
NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/demo-app   3/3     3            3           20s

NAME                                  DESIRED   CURRENT   READY   AGE
replicaset.apps/demo-app-5d9c7b6f8d   3         3         3       20s

NAME                            READY   STATUS    RESTARTS   AGE
pod/demo-app-5d9c7b6f8d-7xkqp   1/1     Running   0          20s
pod/demo-app-5d9c7b6f8d-k2m9z   1/1     Running   0          20s
pod/demo-app-5d9c7b6f8d-wq4tn   1/1     Running   0          20s
```

Look at the names: **Deployment** `demo-app` → **ReplicaSet** `demo-app-5d9c7b6f8d` → **Pods**
`demo-app-5d9c7b6f8d-xxxxx`. Each name contains its parent's name.

> ⏳ `AVAILABLE` stays at 0 for about 10 seconds. That's `minReadySeconds: 10`: a Pod has to stay up
> for 10 s before it counts as available.

### 2. Look at the app

```bash
kubectl port-forward deployment/demo-app 8080:8080
```

Open <http://localhost:8080>. You'll see a **blue** page showing *Version 1.0* and the Pod and node that answered.

> ⚠️ `port-forward` connects to **one** Pod. If that Pod is deleted or restarted, the port-forward stops,
> so just run it again. In lesson 04, **Services** fix this properly.

### 3. Self-healing, part 1: delete a Pod

**Terminal 1** (press `Ctrl+C` to stop the port-forward first):

```bash
kubectl get pods -l app=demo-app
kubectl delete pod <one-of-the-pod-names>
```

Watch **Terminal 2**. The Pod goes `Terminating`, and straight away a **brand-new Pod with a new name** is
created. The ReplicaSet saw 2 Pods instead of 3 and fixed it.

### 4. Self-healing, part 2: crash the app

Start the port-forward again, open <http://localhost:8080> and click **💥 Crash pod**.

```bash
kubectl get pods -l app=demo-app
```

```
NAME                        READY   STATUS    RESTARTS      AGE
demo-app-5d9c7b6f8d-k2m9z   1/1     Running   1 (5s ago)    3m
```

This time the **Pod name stays the same** and `RESTARTS` goes up by 1. Two different kinds of healing:

| What happened | Who fixed it | Result |
|---------------|--------------|--------|
| The Pod was **deleted** | The **ReplicaSet** | A new Pod with a new name |
| The container **crashed** | The **kubelet** on the node | Same Pod, container restarted, RESTARTS +1 |

See the crash in the logs of the *previous* container:

```bash
kubectl logs <pod-name> --previous
```

### 5. Scaling

The quick way (imperative):

```bash
kubectl scale deployment demo-app --replicas=5
kubectl get pods -l app=demo-app -o wide
```

Notice the `NODE` column. The scheduler spreads the Pods across both workers.

**The right way (declarative):** change `replicas: 3` to `replicas: 5` in `deployment.yaml` and run:

```bash
kubectl apply -f 03-deployments/deployment.yaml
```

> 🧠 **Why declarative?** If you scale with `kubectl scale` and later run `kubectl apply` on the file,
> the file wins and you're back to 3. **The YAML file is the source of truth.** Change the file, not the cluster.

Set `replicas` back to `3` and apply again before you continue.

### 6. Experiment: steal a Pod with labels

The ReplicaSet only counts Pods by their **labels**. Change one Pod's label:

```bash
kubectl label pod <one-of-the-pod-names> app=stolen --overwrite
kubectl get pods --show-labels
```

The ReplicaSet now counts only 2 Pods with `app=demo-app` and **creates a new one**. The relabelled
Pod keeps running, but nobody manages it any more. Clean it up:

```bash
kubectl delete pod -l app=stolen
```

### 7. Rolling update: version 2.0

Compare the files: the **only** differences are the image tag and the change-cause note.

```bash
diff 03-deployments/deployment.yaml 03-deployments/deployment-v2.yaml
```

Apply version 2.0 and watch **Terminal 2**:

```bash
kubectl apply -f 03-deployments/deployment-v2.yaml
kubectl rollout status deployment/demo-app
```

```
Waiting for deployment "demo-app" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "demo-app" rollout to finish: 2 out of 3 new replicas have been updated...
...
deployment "demo-app" successfully rolled out
```

Kubernetes created a **second ReplicaSet** and moved Pods across one at a time:

```bash
kubectl get rs -l app=demo-app
```

```
NAME                  DESIRED   CURRENT   READY   AGE
demo-app-5d9c7b6f8d   0         0         0       15m    # old (1.0), kept for rollbacks
demo-app-7f8b9c4d2a   3         3         3       1m     # new (2.0)
```

```mermaid
sequenceDiagram
    participant Old as ReplicaSet 1.0
    participant New as ReplicaSet 2.0
    Note over Old,New: maxSurge 1 · maxUnavailable 0
    New->>New: start Pod 1 (4 Pods total)
    Old->>Old: stop one 1.0 Pod (back to 3)
    New->>New: start Pod 2
    Old->>Old: stop one 1.0 Pod
    New->>New: start Pod 3
    Old->>Old: stop the last 1.0 Pod
    Note over Old,New: never fewer than 3 working Pods
```

Start the port-forward again and refresh: the page is now **green**, *Version 2.0*. 🎉

### 8. A bad release: version 3.0 💥

Every team eventually ships a broken release. Let's do it on purpose:

```bash
kubectl apply -f 03-deployments/deployment-v3-broken.yaml
kubectl get pods -l app=demo-app
```

```
NAME                        READY   STATUS             RESTARTS     AGE
demo-app-7f8b9c4d2a-4hj8s   1/1     Running            0            5m
demo-app-7f8b9c4d2a-9plmx   1/1     Running            0            5m
demo-app-7f8b9c4d2a-tt6qw   1/1     Running            0            5m
demo-app-6c5d8e7f9b-zx2kd   0/1     CrashLoopBackOff   3 (20s ago)  1m
```

Notice:

- The **new Pod keeps crashing** (`CrashLoopBackOff`). Find out why with `kubectl logs <that-pod>`.
- **All three 2.0 Pods are still running**, so your users never noticed. That's `maxUnavailable: 0` protecting you.
- `kubectl rollout status deployment/demo-app` waits for ever (`Ctrl+C` to stop). After 10 minutes
  the Deployment reports `ProgressDeadlineExceeded`.

### 9. Roll back

```bash
kubectl rollout history deployment/demo-app
```

```
REVISION  CHANGE-CAUSE
1         Deploy version 1.0 (blue)
2         Update to version 2.0 (green)
3         Update to version 3.0 (broken!)
```

Undo the last change:

```bash
kubectl rollout undo deployment/demo-app
kubectl rollout status deployment/demo-app
kubectl get pods -l app=demo-app
```

The broken Pod is gone and you're back on **2.0**. Check the history again: revision 2 has become
**revision 4**. A rollback is really just another rollout, back to the old ReplicaSet.

> ⚠️ **Important:** after `rollout undo`, the cluster runs 2.0 but your files say 3.0. The next
> `kubectl apply` of the broken file would break things again. In real life you **fix the
> YAML in Git** and apply that. This idea is called *GitOps*, and there's a bonus video on it later.

---

## Exercises

Try these yourself before you look at [`solutions/`](solutions/).

1. **Scale declaratively.** Run 6 replicas by editing a file, not with `kubectl scale`. How many Pods
   landed on each worker node?
2. **Back to blue.** Roll back to **revision 1** (version 1.0) in one command.
3. **Faster rollouts.** Change the strategy to `maxSurge: 3` and `maxUnavailable: 0`, then update
   to 2.0 again. What's different in Terminal 2, and what's the trade-off?
4. **Delete the ReplicaSet.** Run `kubectl delete rs <current-replicaset>` (not the Deployment). What
   happens, and why?
5. **Generate YAML.** Use `kubectl create deployment ... --dry-run=client -o yaml` to generate a Deployment
   for `nginx:1.29` with 2 replicas. Compare it with `deployment.yaml`. Which fields does it leave out?

[See the solutions →](solutions/)

## Clean up

Leave the Deployment running if you're going straight on to lesson 04, which uses it. Otherwise:

```bash
kubectl delete deployment demo-app
```

Deleting the Deployment also deletes its ReplicaSets and Pods.

## Common problems

| Problem | Cause | Fix |
|---------|-------|-----|
| `selector does not match template labels` | `spec.selector.matchLabels` ≠ `template.metadata.labels` | Make them match |
| `field is immutable` when changing the selector | A Deployment's selector can't change after creation | Delete the Deployment and create it again |
| `ImagePullBackOff` on `ghcr.io/...` | Typo in the image tag, or the image isn't public | Check the tag in the [demo app README](../demo-app/) |
| `rollout status` never finishes | A new Pod is failing | `kubectl get pods`, then `kubectl logs <new-pod>`, then `rollout undo` |
| `port-forward` stops: `lost connection to pod` | That Pod was replaced | Run the port-forward again |

More help: [troubleshooting.md](../troubleshooting.md)

## Going further

- `kubectl rollout pause` / `resume`: batch several changes into one rollout
- The `Recreate` strategy: stop everything, then start the new version (for apps that can't run two versions at once)
- Blue/green and canary deployments (Argo Rollouts, Flagger)

---

**Next lesson → 04 · Services** *(coming soon)*: a stable address in front of these Pods, reachable at `http://localhost:30080`.
