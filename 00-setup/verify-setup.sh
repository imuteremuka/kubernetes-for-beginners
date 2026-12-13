#!/usr/bin/env bash
# Checks that your machine is ready for the course.
# Usage: ./00-setup/verify-setup.sh

PASS=0
FAIL=0

ok()   { echo "✅ $1"; PASS=$((PASS + 1)); }
bad()  { echo "❌ $1"; echo "   👉 $2"; FAIL=$((FAIL + 1)); }
info() { echo "ℹ️  $1"; }

echo "Checking your Kubernetes lab setup..."
echo

# 1. Running inside WSL2 (informational only - Linux/macOS also work)
if grep -qi microsoft /proc/version 2>/dev/null; then
  ok "Running inside WSL2"
else
  info "Not running in WSL - fine if you're on Linux or macOS"
fi

# 2. Docker CLI installed
if command -v docker >/dev/null 2>&1; then
  ok "Docker CLI installed ($(docker --version | cut -d',' -f1))"
else
  bad "Docker CLI not found" "Install Docker Desktop and enable WSL integration for Ubuntu (see 00-setup/README.md, Step 2)"
fi

# 3. Docker engine running
if docker info >/dev/null 2>&1; then
  ok "Docker engine is running"
else
  bad "Docker engine is not reachable" "Start Docker Desktop and wait for 'Engine running'"
fi

# 4. kubectl installed
if command -v kubectl >/dev/null 2>&1; then
  ok "kubectl installed ($(kubectl version --client 2>/dev/null | head -n1))"
else
  bad "kubectl not found" "Follow 00-setup/README.md, Step 3"
fi

# 5. kind installed
if command -v kind >/dev/null 2>&1; then
  ok "kind installed ($(kind version))"
else
  bad "kind not found" "Follow 00-setup/README.md, Step 4"
fi

# 6. Enough memory for Docker (kind needs roughly 4 GB for 3 nodes)
if docker info >/dev/null 2>&1; then
  MEM_BYTES=$(docker info --format '{{.MemTotal}}' 2>/dev/null)
  if [ -n "$MEM_BYTES" ]; then
    MEM_GB=$((MEM_BYTES / 1024 / 1024 / 1024))
    if [ "$MEM_GB" -ge 4 ]; then
      ok "Docker has ${MEM_GB} GB of memory"
    else
      bad "Docker only has ${MEM_GB} GB of memory" "Give WSL/Docker at least 4 GB (see the .wslconfig tip in troubleshooting.md)"
    fi
  fi
fi

# 7. Course cluster (optional at this stage)
if command -v kind >/dev/null 2>&1 && kind get clusters 2>/dev/null | grep -qx "k8s-course"; then
  ok "Course cluster 'k8s-course' exists"
  if kubectl get nodes >/dev/null 2>&1; then
    READY=$(kubectl get nodes --no-headers 2>/dev/null | grep -c " Ready")
    ok "kubectl can reach the cluster (${READY} node(s) Ready)"
  else
    bad "kubectl cannot reach the cluster" "Run: kubectl config use-context kind-k8s-course"
  fi
else
  info "Course cluster not created yet - run: kind create cluster --config 00-setup/kind-config.yaml"
fi

echo
echo "Passed: ${PASS}   Failed: ${FAIL}"
if [ "$FAIL" -eq 0 ]; then
  echo "🎉 You're ready! On to lesson 01."
else
  echo "Fix the ❌ items above, then run this script again."
  exit 1
fi
