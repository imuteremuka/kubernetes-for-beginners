# Course Syllabus

The plan for the whole course: what each lesson covers, what viewers build, and what is
deliberately **left out** so each video stays 15–25 minutes long.

## Guiding principles

1. **One app, upgraded every lesson.** The [demo app](../demo-app/) starts as a single Deployment
   and grows into a full stack in the capstone. Viewers always see the effect of what they just learned.
2. **Never use a concept before it is taught.** Each lesson lists its prerequisites.
3. **Local first, cloud last.** Lessons 00–13 run on kind for free. Only 14–15 cost money.
4. **Every lesson stands alone.** Each folder has the complete manifests for that stage, so a viewer can
   jump to lesson 07 without having done 03–06 that day.
5. **Out of scope goes to "Going further".** Advanced topics get a short link list at the end of a
   lesson, not airtime.

## Demo app journey

```mermaid
flowchart LR
    L03["03 Deployment<br/>v1 → v2 → rollback"] --> L04["04 Service<br/>localhost:30080"]
    L04 --> L05["05 ConfigMap + Secret<br/>message, secret"]
    L05 --> L06["06 dev + prod<br/>namespaces"]
    L06 --> L07["07 PVC + Redis<br/>visits survive"]
    L07 --> L08["08 CronJob<br/>nightly backup"]
    L08 --> L09["09 Ingress<br/>http://localhost"]
    L09 --> L10["10 Probes<br/>self-healing"]
    L10 --> L11["11 Limits + HPA<br/>scales on load"]
    L11 --> L12["12 RBAC + securityContext"]
    L12 --> L13["13 Helm chart"]
    L13 --> L14["14 AKS"]
    L13 --> L15["15 EKS"]
    L14 --> L16["16 Capstone"]
    L15 --> L16
```

---

## Part 1: Foundations

### 00 · Setup ✅
- **Concepts:** WSL2, Docker Desktop, kubectl, kind, contexts
- **Build:** the 3-node `k8s-course` cluster
- **Out of scope:** minikube, k3s, Docker Desktop's built-in Kubernetes

### 01 · What is Kubernetes? ✅
- **Concepts:** why orchestration, cluster architecture, control plane vs worker components, desired state and reconciliation
- **Build:** explore `kube-system`
- **Out of scope:** etcd internals, how the scheduler scores nodes

### 02 · Pods ✅
- **Concepts:** manifests (apiVersion/kind/metadata/spec), labels, imperative vs declarative, logs, exec, port-forward, multi-container Pods, debugging, why bare Pods don't heal
- **Build:** nginx Pod, two-container Pod, fixing a broken Pod
- **Out of scope:** init containers, sidecar lifecycle, static Pods

## Part 2: Running the app

### 03 · Deployments & ReplicaSets ✅
- **Prerequisites:** 02
- **Concepts:** Deployment → ReplicaSet → Pod, selectors, scaling, self-healing, rolling updates (`maxSurge`/`maxUnavailable`), `rollout status/history/undo`
- **Demo app:** deploy `1.0` (blue) with 3 replicas, crash a Pod and watch it come back, update to `2.0` (green), deploy `3.0-broken`, **roll back**
- **Out of scope:** blue/green and canary strategies (going further)

### 04 · Services
- **Prerequisites:** 03
- **Concepts:** why Pod IPs change, ClusterIP, NodePort, LoadBalancer (explained, used in 14–15), selectors and Endpoints, cluster DNS (`svc.namespace.svc.cluster.local`)
- **Demo app:** reach it at `http://localhost:30080`, refresh to see different Pod names, `curl` it by DNS name from a test Pod
- **Out of scope:** headless Services (back in 07), ExternalName, session affinity

### 05 · ConfigMaps & Secrets
- **Prerequisites:** 03, 04
- **Concepts:** env vars vs mounted files, `envFrom`, why Secrets are only base64, rolling out a config change
- **Demo app:** change `APP_MESSAGE` and colour without rebuilding the image, set `APP_SECRET` and show that it's masked
- **Out of scope:** external secret managers (Azure Key Vault / AWS Secrets Manager come back in 14–15), Sealed Secrets

### 06 · Namespaces
- **Prerequisites:** 03–05
- **Concepts:** isolation and organisation, `-n` and default namespace in the context, cross-namespace DNS, a simple ResourceQuota
- **Demo app:** run `dev` (blue) and `prod` (green) copies side by side
- **Out of scope:** NetworkPolicies (going further), multi-tenancy

## Part 3: Data and workloads

### 07 · Volumes & Storage
- **Prerequisites:** 03, 04
- **Concepts:** emptyDir vs persistent storage, PV, PVC, StorageClass and dynamic provisioning, access modes, intro to StatefulSets
- **Demo app:** the visit counter resets on restart, add a PVC, and now it survives. Add **Redis** as a StatefulSet for the capstone
- **Out of scope:** CSI drivers in depth, backups and snapshots

### 08 · Jobs, CronJobs & DaemonSets
- **Prerequisites:** 02, 07
- **Concepts:** run-to-completion work, `completions`/`parallelism`/`backoffLimit`, cron schedules, one Pod per node
- **Demo app:** a CronJob that backs up the visit counter every few minutes, and a DaemonSet log agent on every node
- **Out of scope:** Argo Workflows and other batch frameworks

## Part 4: Production readiness

### 09 · Ingress
- **Prerequisites:** 04
- **Concepts:** Ingress vs Service, Ingress controllers (ingress-nginx on kind), host and path routing, TLS (self-signed). A short note on the newer Gateway API
- **Demo app:** `http://localhost/` → app and `/api` → `/api/info`. Two hostnames for dev/prod
- **Out of scope:** cert-manager and Let's Encrypt (going further), service mesh

### 10 · Health checks (probes)
- **Prerequisites:** 03, 04
- **Concepts:** liveness, readiness and startup probes, what each one does when it fails, tuning `initialDelaySeconds`/`periodSeconds`/`failureThreshold`
- **Demo app:** **🤒 Fail liveness** and watch RESTARTS go up, **🚦 Toggle readiness** and watch the Pod drop out of the Service, `STARTUP_DELAY=30` without a startup probe gives a restart loop, then add one to fix it
- **Out of scope:** gRPC and exec probes in depth

### 11 · Resources & Autoscaling
- **Prerequisites:** 03, 10
- **Concepts:** requests vs limits, CPU throttling vs OOMKilled, QoS classes, metrics-server, `kubectl top`, the Horizontal Pod Autoscaler
- **Demo app:** **🔥 CPU load** and watch the HPA scale from 2 to 6 Pods and back down
- **Out of scope:** VPA, KEDA, Cluster Autoscaler (explained in 14–15)

### 12 · RBAC & Security basics
- **Prerequisites:** 06
- **Concepts:** users vs ServiceAccounts, Role/ClusterRole, RoleBinding, `kubectl auth can-i`, securityContext (non-root, read-only root filesystem, dropped capabilities), Pod Security Standards
- **Demo app:** a read-only "viewer" account for `prod`, and harden the Deployment
- **Out of scope:** OPA/Kyverno policies, image signing (going further)

## Part 5: Packaging and the cloud

### 13 · Helm
- **Prerequisites:** 03–12
- **Concepts:** charts, templates, `values.yaml`, releases, install/upgrade/rollback, installing a public chart
- **Demo app:** turn everything so far into a `k8s-demo-app` chart, then install dev and prod with different values files
- **Out of scope:** writing complex template helpers, publishing to a chart repository

### 14 · Managed Kubernetes on Azure (AKS)
- **Prerequisites:** 13
- **Concepts:** what a managed control plane does for you, node pools, `az aks create`, `az aks get-credentials`, LoadBalancer Services with a public IP, Azure Disk storage, Entra ID sign-in, Key Vault (brief), **cost and clean up**
- **Demo app:** install the Helm chart on AKS and open it on a public IP
- **Viewer needs:** an Azure subscription (free credit works) and the Azure CLI
- **Out of scope:** private clusters, AGIC/App Gateway, Terraform (possible bonus video)

### 15 · Managed Kubernetes on AWS (EKS)
- **Prerequisites:** 13 (14 is helpful for comparison)
- **Concepts:** `eksctl create cluster`, managed node groups, LoadBalancer with an AWS load balancer, EBS storage, IAM and EKS access entries, Secrets Manager (brief), **cost and clean up**
- **Demo app:** install the same Helm chart on EKS
- **Viewer needs:** an AWS account and the AWS CLI + eksctl
- **Extra:** a side-by-side comparison table of AKS and EKS
- **Out of scope:** Fargate, Karpenter, Terraform (possible bonus video)

### 16 · Capstone project
- **Prerequisites:** everything
- **Build:** the demo app plus Redis, behind Ingress, with ConfigMaps/Secrets, probes, an HPA, RBAC, packaged as a Helm chart and deployed to kind *and* one cloud of the viewer's choice
- **Format:** a challenge brief, a marking checklist and a full solution

---

## Video conventions

- **Length:** 15–25 minutes. If a lesson runs longer, split it into "Part A / Part B" rather than rushing.
- **Structure:** hook (30 s) → concept with diagram → hands-on → exercise challenge → clean up → teaser for the next lesson.
- **Tags:** after recording, tag the commit `ep-NN` so the code always matches the video.
- **Cloud lessons:** start *and* end with the cost warning and the delete command.

## Possible bonus videos

- Terraform for AKS and EKS
- GitOps with Argo CD
- Monitoring with Prometheus and Grafana
- NetworkPolicies
- CKA/CKAD exam tips
