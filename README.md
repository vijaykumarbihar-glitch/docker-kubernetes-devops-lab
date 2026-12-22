# Docker & Kubernetes DevOps Lab (Environments + Detailed Notes)

![Docker](https://img.shields.io/badge/Docker-Multi--Stage_Hardened-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Kustomize_Dev%2FProd-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)
![Security](https://img.shields.io/badge/DevSecOps-Non--Root_%7C_Trivy_%7C_NetworkPolicy-238636?style=for-the-badge)

Hands-on **Docker & Kubernetes** production-style environment built for DevOps engineering practice, **Dev vs. Prod Kustomize overlays**, hardened non-root containers, and interview-ready technical notes.

## Repository Structure

```text
.
├── app/
│   ├── server.py                # Lightweight Python health/info HTTP service
│   └── Dockerfile               # Multi-stage hardened non-root Dockerfile
├── docker-compose.yml           # Local Docker dev environment
├── k8s/
│   ├── base/                    # Shared K8s manifests (Deployment, Service, ConfigMap, NetworkPolicy)
│   └── overlays/
│       ├── dev/                 # Dev environment (1 replica, debug log level, dev namespace)
│       └── prod/                # Prod environment (3 replicas, HPA, stricter resources, prod namespace)
├── docs/
│   ├── DOCKER_NOTES.md          # Complete Docker concepts, security & cheat sheet
│   └── KUBERNETES_NOTES.md      # Complete K8s architecture, objects, RBAC & troubleshooting notes
└── .github/workflows/
    └── container-ci.yml         # Docker build + Trivy scan + Kustomize manifest validation
```

## Quick Start

### 1. Run Locally with Docker Compose
```bash
docker compose up --build -d
curl http://localhost:8080/health
docker compose logs -f
docker compose down
```

### 2. Render & Deploy Kubernetes Environments (Kustomize)
```bash
# Preview rendered manifests
kubectl kustomize k8s/overlays/dev
kubectl kustomize k8s/overlays/prod

# Apply to cluster (kind / minikube / AKS)
kubectl apply -k k8s/overlays/dev
kubectl apply -k k8s/overlays/prod
```

## Detailed Notes
- 🐳 [**Docker Complete Notes**](docs/DOCKER_NOTES.md)
- ☸️ [**Kubernetes Complete Notes**](docs/KUBERNETES_NOTES.md)

> Maintained by **Vijay Kumar** — DevSecOps Engineer & Azure Cloud Architect | [LinkedIn](https://www.linkedin.com/in/vijay-kumar-hwl)