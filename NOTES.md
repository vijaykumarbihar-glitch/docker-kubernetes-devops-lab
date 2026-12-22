# Master Learning Roadmap — Docker & Kubernetes (Basic → Advanced)

Welcome to the complete **Basic → Intermediate → Advanced** study & hands-on guide for this repository!

## Recommended Study Order

1. **Docker Foundations → Production Hardening**  
   Read [**`docs/DOCKER_NOTES.md`**](docs/DOCKER_NOTES.md)
   - *Level 1 (Basic)*: Architecture (`dockerd`, `containerd`, namespaces, cgroups), lifecycle commands, `CMD` vs `ENTRYPOINT`
   - *Level 2 (Intermediate)*: Layer caching, `.dockerignore`, Volumes, Networks, Docker Compose
   - *Level 3 (Advanced)*: Multi-stage builds, non-root security hardening, BuildKit secrets, exit codes (`137`/`143`), Trivy scanning

2. **Hands-On Docker Lab**
   - Inspect [`app/server.py`](app/server.py), [`app/Dockerfile`](app/Dockerfile) & [`docker-compose.yml`](docker-compose.yml)
   - Run `docker compose up --build -d` and hit `http://localhost:8080/health`

3. **Kubernetes Foundations → Enterprise AKS/EKS Operations**  
   Read [**`docs/KUBERNETES_NOTES.md`**](docs/KUBERNETES_NOTES.md)
   - *Level 1 (Basic)*: Control plane vs worker nodes, Pod/Deployment/StatefulSet/DaemonSet/Job, `kubectl`
   - *Level 2 (Intermediate)*: Services, Ingress, ConfigMaps vs Secrets, Probes, Requests/Limits, Kustomize overlays
   - *Level 3 (Advanced)*: RBAC, NetworkPolicy, PSA, HPA/PDB/Cluster Autoscaler, Blue/Green & Canary, CrashLoopBackOff debugging

4. **Hands-On Kubernetes Lab (Dev vs Prod)**
   - Render & compare: `kubectl kustomize k8s/overlays/dev` vs `kubectl kustomize k8s/overlays/prod`
   - Review CI automation: [`.github/workflows/container-ci.yml`](.github/workflows/container-ci.yml)