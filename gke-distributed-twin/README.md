# GKE Distributed Cyber-Physical Twin (LCAC-K8s)

A cloud-native, distributed digital twin of the **2012 LCAC (Level-based Convergecast with Adaptive Clustering)** algorithm and its **2026 Agentic AI Swarm**, deployed on **Google Kubernetes Engine (GKE)**.

---

## 🌟 Architecture Overview

In this environment:
* **Tiles / Sectors** are mapped to **Kubernetes Namespaces** (`sector-nw`, `sector-ne`, `sector-sw`, `sector-se`).
* **Sensors** are mapped to **Kubernetes Pods** running discrete container runtimes.
* **Base Station (Sink)** runs as a **StatefulSet** (`root-sink`) with static cluster DNS (`sink.wsn-core.svc.cluster.local`) and hosts the **Web Observation Cockpit**.
* **RF Physics & Collisions** are arbitrated by a **Spatial RF Broker** simulating radio path loss and carrier sense overlap.
* **Battery Exhaustion** uses Heinzelman's first-order radio equations ($E = E_{\text{tx}} + E_{\text{rx}} + E_{\text{idle}}$). When energy reaches $0.0\text{ J}$, the pod fails its `/healthz` **Liveness Probe** and goes offline.
* **Autonomic Adaptation** is driven by an **Operator** using Gemini Flash to inspect cluster-wide telemetry and recommend dynamic sector policies.

---

## 🚀 Quickstart: Local Execution (No Docker/K8s Needed!)

You can run the entire 16-node distributed cluster, broker, sink, and observation portal right on your workstation with a single Python command:

```bash
cd gke-distributed-twin
python local_runner.py
```

### What happens:
1. Spawns the **Spatial RF Broker** on port `9050`.
2. Spawns the **Root Sink Base Station** on port `9000`.
3. Spawns **16 independent sensor node processes** across 4 sectors on ports `8101`–`8116`.
4. Spawns the **Autonomic Gemini Operator** continuously monitoring sector health.
5. **Open your browser to [http://localhost:9000](http://localhost:9000)** to view the live Cyber-Physical Observation Cockpit!

Press `Ctrl+C` in your terminal to cleanly terminate all 19 processes.

---

## 🐳 Quickstart: Docker Compose

To test the containerized topology in Docker Desktop:

```bash
cd gke-distributed-twin
docker compose up --build
```

Access the UI at `http://localhost:9000`.

---

## ☸️ Deploying to Google Kubernetes Engine (GKE)

### 1. Build and Push Container Images
```bash
PROJECT_ID="your-gcp-project-id"

# Build and push to Google Container Registry / Artifact Registry
docker build -f Dockerfile.broker -t gcr.io/$PROJECT_ID/spatial-rf-broker:latest .
docker push gcr.io/$PROJECT_ID/spatial-rf-broker:latest

docker build -f Dockerfile.sink -t gcr.io/$PROJECT_ID/root-sink:latest .
docker push gcr.io/$PROJECT_ID/root-sink:latest

docker build -f Dockerfile.sensor -t gcr.io/$PROJECT_ID/sensor-node:latest .
docker push gcr.io/$PROJECT_ID/sensor-node:latest
```

### 2. Connect to your GKE Cluster
```bash
gcloud container clusters get-credentials my-lcac-cluster --region us-central1
```

### 3. Deploy Kubernetes Manifests
```bash
# 1. Create Namespaces
kubectl apply -f k8s/00-namespaces.yaml

# 2. Register Custom Resource Definition (CRD)
kubectl apply -f k8s/01-crd-sensor-sector.yaml

# 3. Deploy Infrastructure (Spatial Broker & Root Sink) in wsn-core
kubectl apply -f k8s/02-spatial-broker.yaml
kubectl apply -f k8s/03-root-sink.yaml

# 4. Deploy Sensor Pods across Sectors
kubectl apply -f k8s/04-sensor-sectors.yaml

# 5. Apply Network Isolation Policies
kubectl apply -f k8s/05-network-policies.yaml

# 6. Deploy Gemini Autonomic Operator
kubectl apply -f k8s/06-operator.yaml
```

### 4. Access the Live GKE Observation Cockpit
Retrieve the external IP of the Root Sink LoadBalancer:
```bash
kubectl get svc root-sink -n wsn-core
```
Open `http://<EXTERNAL-IP>` in your browser to monitor the live GKE cluster swarm.
