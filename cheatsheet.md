# kubectl Cheatsheet

The commands you'll use most in this course. `k` is the alias set up in [00 · Setup](00-setup/).

## Cluster & context

```bash
kubectl cluster-info                      # is the cluster reachable?
kubectl get nodes -o wide                 # list nodes with their IPs
kubectl config get-contexts               # which clusters can I talk to?
kubectl config use-context kind-k8s-course
kubectl config set-context --current --namespace=<ns>   # change the default namespace
```

## Viewing things

```bash
kubectl get pods                          # pods in the current namespace
kubectl get pods -A                       # pods in all namespaces
kubectl get pods -o wide                  # plus IP and node
kubectl get pods --show-labels
kubectl get pods -l app=web               # filter by label
kubectl get pods -w                       # watch for changes live
kubectl get all                           # the common resources together
kubectl get pod <name> -o yaml            # the full object
kubectl describe pod <name>               # details + Events (debug here first!)
kubectl get events --sort-by=.lastTimestamp
```

## Creating & changing

```bash
kubectl apply -f file.yaml                # create or update from a file
kubectl apply -f folder/                  # every file in a folder
kubectl delete -f file.yaml
kubectl delete pod <name>
kubectl edit deployment <name>            # edit a live object in your editor
kubectl run test --image=nginx:1.29       # quick one-off pod
```

## Generating YAML (don't write it from scratch)

```bash
kubectl run web --image=nginx:1.29 --dry-run=client -o yaml > pod.yaml
kubectl create deployment web --image=nginx:1.29 --dry-run=client -o yaml > deploy.yaml
```

## Debugging

```bash
kubectl logs <pod>                        # container output
kubectl logs <pod> -f                     # follow live
kubectl logs <pod> --previous             # logs from the last crash
kubectl logs <pod> -c <container>         # pick a container in a multi-container pod
kubectl exec -it <pod> -- sh              # shell inside the container
kubectl port-forward pod/<pod> 8080:80    # test via http://localhost:8080
kubectl top pods                          # CPU/memory (needs metrics-server, lesson 10)
```

## Documentation built into kubectl

```bash
kubectl explain pod
kubectl explain pod.spec.containers       # drill into any field
kubectl api-resources                     # every resource type, with short names
```

## Short names

| Long | Short |
|------|-------|
| pods | `po` |
| services | `svc` |
| deployments | `deploy` |
| replicasets | `rs` |
| namespaces | `ns` |
| configmaps | `cm` |
| nodes | `no` |
| persistentvolumeclaims | `pvc` |
| ingresses | `ing` |

## kind

```bash
kind get clusters
kind create cluster --config 00-setup/kind-config.yaml
kind delete cluster --name k8s-course
kind load docker-image myapp:1.0 --name k8s-course   # use a local image without a registry
```
