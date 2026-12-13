# Kubernetes for Beginners

A hands-on, step-by-step Kubernetes course that goes with my YouTube tutorial series.
Every lesson has a video, a short explanation, commands you can copy, exercises and
solutions. Everything runs on your own laptop, so you don't need a cloud account or a credit card.

> **Kubernetes (k8s)** is an open-source container orchestration platform. You describe
> the state you want your applications in, and Kubernetes keeps working to make the
> cluster match it. It schedules containers, restarts the ones that fail, scales them
> and routes traffic to them.

---

## 🗺️ Course map

Do the lessons in order. Each one builds on the one before it.

| # | Lesson | What you'll learn | Video |
|---|--------|-------------------|-------|
| 00 | [Setup](00-setup/) | Install WSL2, Docker, kubectl and kind, then create your first cluster | 🎥 *coming soon* |
| 01 | [What is Kubernetes?](01-what-is-kubernetes/) | Why Kubernetes exists, cluster architecture, desired state | 🎥 *coming soon* |
| 02 | [Pods](02-pods/) | The smallest unit in Kubernetes: create, inspect, debug and delete | 🎥 *coming soon* |
| 03 | [Deployments & ReplicaSets](03-deployments/) | Self-healing, scaling, rolling updates and rollbacks | 🎥 *coming soon* |
| 04 | Services | Giving pods a stable address, plus ClusterIP and NodePort | 🚧 planned |
| 05 | ConfigMaps & Secrets | Keeping configuration out of your images | 🚧 planned |
| 06 | Namespaces | Organising and isolating workloads (dev and prod) | 🚧 planned |
| 07 | Volumes & Storage | Keeping data when pods restart, PVCs, Redis as a StatefulSet | 🚧 planned |
| 08 | Jobs, CronJobs & DaemonSets | One-off tasks, scheduled tasks, one Pod per node | 🚧 planned |
| 09 | Ingress | Reaching your apps from outside the cluster with HTTP routing | 🚧 planned |
| 10 | Health checks (probes) | Liveness, readiness and startup probes | 🚧 planned |
| 11 | Resources & Autoscaling | Requests, limits and the Horizontal Pod Autoscaler | 🚧 planned |
| 12 | RBAC & Security basics | Service accounts, roles and least privilege | 🚧 planned |
| 13 | Helm | Packaging the demo app as a chart | 🚧 planned |
| 14 | Kubernetes on Azure (AKS) | Deploying the chart to AKS ☁️ | 🚧 planned |
| 15 | Kubernetes on AWS (EKS) | Deploying the same chart to EKS ☁️ | 🚧 planned |
| 🏁 16 | Capstone project | Everything together: app + Redis + Ingress + HPA + Helm, local and cloud | 🚧 planned |

📋 The detailed plan for every lesson is in the **[syllabus](docs/SYLLABUS.md)**.

## 🎯 The demo app

From lesson 03 onwards we deploy one [demo app](demo-app/) and upgrade it in every lesson.
It shows its version, colour and the Pod that served each request, and it has buttons that crash
it or load its CPU, so you can *see* Kubernetes heal and scale it.

## 📚 Reference

- [kubectl cheatsheet](cheatsheet.md): the commands you'll use every day
- [Troubleshooting](troubleshooting.md): what to do when a pod won't start
- [Glossary](glossary.md): Kubernetes words explained in plain language

## 🚀 Quick start

```bash
# 1. Get the code (inside your WSL terminal)
git clone https://github.com/imuteremuka/kubernetes-for-beginners.git
cd kubernetes-for-beginners

# 2. Follow the setup lesson, then check everything works
./00-setup/verify-setup.sh

# 3. Create the course cluster
kind create cluster --config 00-setup/kind-config.yaml
```

## 🧭 How each lesson works

Every lesson folder follows the same pattern:

1. **🎥 Video**: watch the episode first
2. **What you'll learn**: the goals of the lesson
3. **Concept**: a short explanation with a diagram
4. **Hands-on**: numbered steps, each with the output you should see
5. **Exercises**: try it yourself (answers are in `solutions/`)
6. **Clean up**: delete what you created
7. **Next lesson →**

> 💡 **Tip:** Type the commands yourself rather than copy-pasting them. You learn much more that way.

## 🏷️ Matching the code to a video

Each video has a Git tag (`ep-00`, `ep-01`, ...). If the repo has changed since
a video was recorded, you can get exactly the code shown in it:

```bash
git checkout ep-02
```

## 🖥️ Requirements

- Windows 10/11 with **WSL2** (this course is written for WSL2, and the commands also work on Linux and macOS)
- 8 GB RAM minimum (16 GB recommended)
- About 10 GB of free disk space
- No prior Kubernetes knowledge. Knowing basic Docker helps but isn't required.
- Lessons 14–15 only: an Azure subscription and an AWS account. **These lessons cost money**, so always run the clean-up step at the end.

## 🤝 Questions & feedback

Found a mistake or got stuck? [Open an issue](https://github.com/imuteremuka/kubernetes-for-beginners/issues).
Please include the lesson number, the command you ran and the full error message.

If this helps you, give the repo a ⭐ and subscribe to the channel!
