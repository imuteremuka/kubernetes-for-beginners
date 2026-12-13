# 03 · Deployments: Solutions

> Try the exercises yourself first! 🙂

## 1. Scale declaratively

Change `replicas: 3` to `replicas: 6` in your file (or use [`deployment-6-replicas.yaml`](deployment-6-replicas.yaml)):

```bash
kubectl apply -f 03-deployments/solutions/deployment-6-replicas.yaml
kubectl get pods -l app=demo-app -o wide
```

Count the Pods per node in the `NODE` column. Usually it's **3 on each worker**: the scheduler
spreads Pods from the same ReplicaSet across nodes where it can. To count them:

```bash
kubectl get pods -l app=demo-app -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort | uniq -c
```

> No Pods on the control-plane node? Correct. It has a *taint* that keeps normal workloads off it.

## 2. Back to blue

```bash
kubectl rollout history deployment/demo-app
kubectl rollout undo deployment/demo-app --to-revision=1
```

Refresh the page through a port-forward and it's blue again (version 1.0).

## 3. Faster rollouts

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 3
    maxUnavailable: 0
```

All 3 new Pods start **at the same time** (6 Pods for a moment), then the 3 old ones stop together.

| | `maxSurge: 1` | `maxSurge: 3` |
|-|---------------|---------------|
| Speed | Slower, one at a time | Fast, all at once |
| Extra capacity needed | +1 Pod | +3 Pods (double) |
| Risk | A bad release reaches 1 Pod | A bad release reaches every new Pod at once (old ones still serve, thanks to `maxUnavailable: 0`) |

## 4. Delete the ReplicaSet

```bash
kubectl get rs -l app=demo-app
kubectl delete rs <current-replicaset>
```

The Pods are deleted along with it, and **the Deployment immediately creates a new ReplicaSet with the same name**
and 3 new Pods. The Deployment is a controller too: it saw its ReplicaSet was missing and fixed it.
It's reconciliation again, one level higher.

## 5. Generate YAML

```bash
kubectl create deployment web --image=nginx:1.29 --replicas=2 --dry-run=client -o yaml
```

The generated file has the basics (`replicas`, `selector`, `template`) plus some empty fields
(`strategy: {}`, `resources: {}`, `status: {}`). It leaves out everything we added on purpose:

- the rolling update settings (`maxSurge`, `maxUnavailable`)
- `minReadySeconds`
- the `change-cause` annotation
- the `env` / downward API settings
- the container port

**Tip:** generating YAML like this is the quickest way to start a new manifest. Then you add what you need.
