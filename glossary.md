# Glossary

Kubernetes words explained in plain language. The lesson in brackets is where each one is covered.

| Term | Plain-language meaning |
|------|------------------------|
| **Cluster** | A group of machines (nodes) that Kubernetes manages as one system. *(01)* |
| **Node** | One machine in the cluster. In kind, each node is a Docker container. *(01)* |
| **Control plane** | The "brain" of the cluster: the API server, etcd, the scheduler and the controllers. *(01)* |
| **Worker node** | A node that runs your application Pods. *(01)* |
| **kube-apiserver** | The front door to the cluster. Every command goes through it. *(01)* |
| **etcd** | The database that stores the cluster's state. *(01)* |
| **Scheduler** | Picks which node each new Pod should run on. *(01)* |
| **Controller** | A loop that keeps watching and makes actual state match desired state. *(01)* |
| **kubelet** | The agent on each node that starts and watches that node's Pods. *(01)* |
| **kube-proxy** | Sets up networking rules on each node so traffic can reach Pods. *(01)* |
| **Desired state** | What you *want*, written in YAML. *(01)* |
| **Reconciliation** | Kubernetes continuously closing the gap between desired and actual state. *(01)* |
| **Self-healing** | Kubernetes replacing failed Pods automatically (needs a controller such as a Deployment). *(01, 03)* |
| **Container** | A packaged app plus everything it needs to run. |
| **Image** | The template a container is created from, e.g. `nginx:1.29`. |
| **Pod** | The smallest deployable unit: one or more containers that share network and storage. *(02)* |
| **Manifest** | A YAML file that describes a Kubernetes object. *(02)* |
| **Label** | A key/value tag on an object (`app: web`), used to find and group things. *(02)* |
| **Selector** | A filter that matches objects by their labels. *(02, 03)* |
| **kubectl** | The command-line tool for talking to Kubernetes. *(00)* |
| **kind** | "Kubernetes IN Docker". Runs a whole cluster on your laptop. *(00)* |
| **Context** | A saved kubectl connection: which cluster, which user, which namespace. *(00)* |
| **Imperative** | Telling Kubernetes *what to do* (`kubectl run ...`). *(02)* |
| **Declarative** | Telling Kubernetes *what you want* (`kubectl apply -f file.yaml`). *(02)* |
| **ReplicaSet** | Keeps a set number of identical Pods running. *(03)* |
| **Deployment** | Manages ReplicaSets and gives you rolling updates and rollbacks. *(03)* |
| **Service** | A stable name and IP address in front of a changing group of Pods. *(04)* |
| **ConfigMap** | Non-secret configuration that you pass into Pods. *(05)* |
| **Secret** | Sensitive configuration (passwords, tokens). Base64-encoded, **not** encrypted, by default. *(05)* |
| **Namespace** | A virtual folder inside the cluster for grouping and isolating resources. *(06)* |
| **Volume** | Storage that a Pod's containers can use. *(02, 07)* |
| **PersistentVolumeClaim (PVC)** | A Pod's request for storage that outlives the Pod. *(07)* |
| **Ingress** | HTTP/HTTPS routing from outside the cluster to Services. *(08)* |
| **Probe** | A health check: liveness (restart it?), readiness (send it traffic?), startup. *(09)* |
| **Requests / Limits** | The minimum CPU and memory a container is guaranteed, and the maximum it can use. *(10)* |
| **HPA** | Horizontal Pod Autoscaler. Adds or removes Pods based on load. *(10)* |
| **RBAC** | Role-Based Access Control: who can do what in the cluster. *(11)* |
| **Helm** | A package manager for Kubernetes apps ("charts"). *(12)* |
| **AKS / EKS** | Managed Kubernetes on Azure and on AWS. *(13)* |
