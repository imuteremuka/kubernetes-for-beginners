# 01 · What is Kubernetes?

🎥 **Video:** *coming soon*

## What you'll learn

- The problem Kubernetes solves
- What a **cluster**, a **node** and a **pod** are
- The parts of the **control plane** and the **worker nodes**, and what each one does
- **Desired state** and the **reconciliation loop**, the single most important idea in Kubernetes

**Time:** about 20 minutes · **Prerequisites:** [00 · Setup](../00-setup/)

---

## The problem

Containers (for example, Docker) solved "it works on my machine". But in production you have to answer questions like these:

- I have 50 containers. **Which server** should each one run on?
- A container crashed at 3 a.m. **Who restarts it?**
- Traffic doubled. **How do I add more copies**, and how does traffic reach them?
- I'm releasing version 2. **How do I update without downtime**, and roll back if it breaks?

Doing all this by hand doesn't scale. **Kubernetes does it for you.**

## The definition

> **Kubernetes** is an open-source container orchestration platform that runs containerised
> applications across a cluster of machines. You declare the desired state of your
> applications, and Kubernetes keeps working to make the cluster match that state: it
> restarts or replaces failed containers, scales workloads and distributes traffic.

## Desired state: the key idea

You don't tell Kubernetes *how* to do things step by step. You tell it *what you want*:

```yaml
# "I want 3 copies of nginx running"
replicas: 3
```

Kubernetes then runs a **reconciliation loop** that never stops:

```mermaid
flowchart LR
    A[Desired state<br/>'I want 3 pods'] --> B{Compare}
    C[Actual state<br/>'2 pods running'] --> B
    B -- different --> D[Take action<br/>'start 1 more pod']
    D --> C
    B -- same --> E[Do nothing,<br/>keep watching]
    E --> B
```

If a pod dies, the actual state (2) no longer matches the desired state (3), so Kubernetes starts a new pod.
This is what people mean by **self-healing**.

> 🏠 **Analogy:** A thermostat. You set 22 °C (desired state). It keeps measuring the room
> (actual state) and turns the heating on or off to close the gap. You never tell it *how* to heat.

## Cluster architecture

A **cluster** is a group of machines (**nodes**) that work together.

```mermaid
flowchart TB
    U([You: kubectl]) --> API

    subgraph CP["Control plane (the brain)"]
        API[kube-apiserver<br/>front door for every request]
        ETCD[(etcd<br/>cluster database)]
        SCH[kube-scheduler<br/>chooses a node for each pod]
        CM[controller-manager<br/>runs the reconciliation loops]
        API <--> ETCD
        SCH <--> API
        CM <--> API
    end

    subgraph W1["Worker node 1"]
        K1[kubelet] --> P1[Pod]
        K1 --> P2[Pod]
        KP1[kube-proxy]
    end

    subgraph W2["Worker node 2"]
        K2[kubelet] --> P3[Pod]
        KP2[kube-proxy]
    end

    API <--> K1
    API <--> K2
```

### Control plane components

| Component | What it does | Analogy |
|-----------|--------------|---------|
| **kube-apiserver** | The only way in. kubectl and every other component talk to it | Reception desk |
| **etcd** | A key-value database that stores the whole state of the cluster | The company's filing cabinet |
| **kube-scheduler** | Decides which node a new pod should run on | Seating planner |
| **kube-controller-manager** | Runs the loops that keep actual state equal to desired state | Managers checking the work |

### Worker node components

| Component | What it does |
|-----------|--------------|
| **kubelet** | The agent on each node. It makes sure the pods it's been given are running |
| **container runtime** | Actually runs the containers (containerd in kind) |
| **kube-proxy** | Sets up networking so traffic can reach pods |

## What happens when you run `kubectl apply`?

1. **kubectl** sends your YAML to the **API server**.
2. The API server checks it and saves it in **etcd**.
3. The **scheduler** sees a pod with no node yet and picks one.
4. The **kubelet** on that node sees the pod has been given to it and tells the runtime to start the container.
5. The **controllers** keep watching. If anything drifts, they fix it.

---

## Hands-on: see it in your own cluster

Make sure your cluster from lesson 00 is running, then:

```bash
# The nodes (machines) in your cluster
kubectl get nodes

# The control plane components run as pods in the kube-system namespace
kubectl get pods -n kube-system -o wide
```

You'll see pods such as `etcd-k8s-course-control-plane`, `kube-apiserver-...`,
`kube-scheduler-...` and `kube-controller-manager-...`. These are the components from the diagram above.
You'll also see a `kube-proxy-...` pod on **every** node.

```bash
# Ask the API server which kinds of resources it knows about
kubectl api-resources | head -20
```

## Exercises

1. Which node do the `etcd`, `kube-apiserver` and `kube-scheduler` pods run on? Why?
2. How many `kube-proxy` pods are there? Why that number?
3. In your own words, what's the difference between *desired state* and *actual state*?

<details>
<summary>Answers</summary>

1. On the **control-plane** node (`k8s-course-control-plane`), because those are control plane components.
2. **Three**, one per node. kube-proxy has to run on every node so that each node can route traffic to pods.
3. Desired state is what you asked for, written in YAML. Actual state is what's really running right now. Kubernetes keeps working to make actual state match desired state.

</details>

## Clean up

Nothing to clean up. This lesson only read information from the cluster.

---

**Next lesson → [02 · Pods](../02-pods/)**
