# 02 · Pods: Solutions

> Try the exercises yourself first! 🙂

## 1. Write your own Pod

See [`apache-pod.yaml`](apache-pod.yaml).

```bash
kubectl apply -f 02-pods/solutions/apache-pod.yaml
kubectl get pod apache
```

## 2. Find the node

```bash
kubectl get pod apache -o wide
```

The `NODE` column shows where it's running. Another way to get it:

```bash
kubectl get pod apache -o jsonpath='{.spec.nodeName}'
```

## 3. Fix the broken Pod

The image `nginx:9.99-does-not-exist` doesn't exist. Change it to a real tag (see [`fixed-pod.yaml`](fixed-pod.yaml)):

```bash
kubectl delete pod broken-pod
kubectl apply -f 02-pods/solutions/fixed-pod.yaml
kubectl get pod broken-pod
```

> Why delete it first? Most Pod fields **can't be changed** after the Pod is created (the image is
> one of the few exceptions). Deleting and re-creating it always works, and Deployments (lesson 03)
> do this for you.

## 4. Labels

```bash
kubectl get pods -l lesson=02
```

## 5. Explore

```bash
kubectl explain pod.spec.containers.workingDir
```

The field is `workingDir`. `kubectl explain` is the built-in documentation, so use it whenever
you forget a field name.
