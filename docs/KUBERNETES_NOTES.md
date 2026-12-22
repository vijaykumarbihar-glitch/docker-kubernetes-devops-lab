# Kubernetes Complete Notes — Basic to Advanced

> Complete DevOps & AKS/EKS-ready guide from **Architecture & Core Objects** to **Kustomize Environments, Networking, RBAC, NetworkPolicy, Autoscaling, Helm/GitOps, and CrashLoopBackOff Troubleshooting**.

---

## 🟢 Level 1: BASIC (Architecture & Core Objects)

### 1.1 Cluster Architecture
- **Control Plane (The Brain)**:
  - **`kube-apiserver`**: Single entry point for all `kubectl` and controller calls.
  - **`etcd`**: Distributed key-value database storing the entire cluster state (back this up!).
  - **`kube-scheduler`**: Picks the best Worker Node for newly created Pods.
  - **`kube-controller-manager`**: Runs reconciliation loops (*desired state == actual state*).
  - **`cloud-controller-manager`**: Bridges K8s with Azure (AKS Load Balancers, Disks, Routes).
- **Worker Nodes (The Muscle)**:
  - **`kubelet`**: Node agent ensuring Pod containers stay running & healthy.
  - **`kube-proxy`**: Programs Service networking (`iptables` / `IPVS`).
  - **Container Runtime**: `containerd` / CRI-O (pulls images & runs containers).

### 1.2 Core Workload Types
| Resource | Purpose | Example |
| :--- | :--- | :--- |
| **Pod** | Smallest unit (1+ containers sharing IP & volumes) | Single app + sidecar proxy |
| **Deployment** | Stateless apps, rolling updates, rollback, scaling | Web API / Frontend |
| **StatefulSet** | Ordered startup, stable DNS & sticky storage | PostgreSQL, Kafka, Redis |
| **DaemonSet** | Exactly 1 Pod per Node | Log shipper, Prometheus node-exporter |
| **Job / CronJob** | Run-to-completion / scheduled tasks | DB migration, nightly report |

### 1.3 Everyday `kubectl` Basics
```bash
kubectl get nodes -o wide
kubectl get pods -A
kubectl apply -f manifest.yaml
kubectl describe pod <pod> -n <ns>
kubectl logs <pod> -n <ns> -f
kubectl exec -it <pod> -n <ns> -- sh
kubectl delete pod <pod> -n <ns>
```

---

## 🟡 Level 2: INTERMEDIATE (Networking, Config, Probes & Kustomize)

### 2.1 Service Types & Ingress
- **`ClusterIP`** (default): Internal-only virtual IP inside cluster.
- **`NodePort`**: Opens static port (`30000–32767`) on every node.
- **`LoadBalancer`**: Provisions cloud LB (e.g., Azure Load Balancer) with external/internal IP.
- **`Ingress`**: L7 HTTP/HTTPS router (host/path routing, TLS termination, rate limiting — NGINX / AGIC / Envoy).

### 2.2 ConfigMaps vs Secrets
- **ConfigMap**: Non-sensitive config (`APP_ENV`, `LOG_LEVEL`).
- **Secret**: Only **base64-encoded** by default (NOT encrypted!). In production, enable etcd encryption at rest + **Azure Key Vault CSI Driver** or **External Secrets Operator**.

### 2.3 Probes & Resource Governance
- **Startup Probe**: Protects slow-booting apps from getting killed early.
- **Liveness Probe**: Restarts container when deadlocked.
- **Readiness Probe**: Adds/removes Pod IP from Service endpoints (zero bad traffic!).
- **Requests vs Limits**:
  - `requests` = guaranteed CPU/RAM used by the **scheduler**.
  - `limits` = hard cap. Exceeding CPU limit → **throttling**. Exceeding Memory limit → **OOMKilled (Exit 137)**!

### 2.4 Kustomize (`base/` + `overlays/`)
Maintain **one shared base** and patch only what differs per environment (`dev` vs `prod` namespace, replicas, ConfigMap values, HPA) — zero duplicate YAML sprawl!
```bash
kubectl kustomize k8s/overlays/dev
kubectl apply -k k8s/overlays/prod
```

---

## 🔴 Level 3: ADVANCED (Security, Scaling, Availability & Debugging)

### 3.1 Production Security & Zero-Trust Controls
- **RBAC**: `Role` / `ClusterRole` (verbs + resources) bound via `RoleBinding` / `ClusterRoleBinding`. Always disable unused tokens: `automountServiceAccountToken: false`.
- **NetworkPolicy**: Default deny ingress/egress, then explicitly allow DNS (`53`), app ports, and backend DBs. *(Requires a CNI supporting NetworkPolicy like Calico / Cilium / Azure CNI Powered by Cilium!)*
- **Pod SecurityContext**: `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`.
- **Pod Security Admission (PSA)**: Enforce `restricted` profile on Prod namespaces.

### 3.2 High Availability & Autoscaling
- **HPA (HorizontalPodAutoscaler)**: Scales **Pods** horizontally (CPU, memory, or custom metrics via KEDA).
- **Cluster Autoscaler / Karpenter**: Scales **Worker Nodes** when Pods stay `Pending` due to capacity.
- **PDB (PodDisruptionBudget)**: Guarantees minimum available Pods during node drains/upgrades (`minAvailable: 2`).
- **Topology Spread Constraints / Anti-Affinity**: Spreads replicas across different nodes & Availability Zones.

### 3.3 Deployment Strategies
- **RollingUpdate** (default): Gradually replaces old Pods (`maxSurge`, `maxUnavailable`).
- **Blue/Green**: Two identical versions; flip Service/Ingress selector instantaneously.
- **Canary**: Route 5–10% traffic to v2, verify metrics, then ramp up to 100%.

### 3.4 Master Troubleshooting Flowchart
| Pod Status | First Command | Common Root Causes |
| :--- | :--- | :--- |
| **`Pending`** | `kubectl describe pod` | Insufficient CPU/RAM, node taint/selector mismatch, unbound PVC |
| **`ImagePullBackOff`** | `kubectl describe pod` | Wrong image tag, missing ACR `AcrPull` / `imagePullSecret`, private DNS |
| **`CrashLoopBackOff`** | `kubectl logs --previous` | Bad env/config, app crash, failing liveness probe, OOMKilled (137) |
| **`CreateContainerConfigError`** | `kubectl describe pod` | Missing ConfigMap or Secret key referenced by Deployment |
| **`Service unreachable`** | `kubectl get endpoints <svc>` | Label selector mismatch or failing Readiness Probe! |

```bash
# Advanced debug commands
kubectl get events -n <ns> --sort-by='.lastTimestamp'
kubectl top pods -n <ns>
kubectl rollout status deployment/<name> -n <ns>
kubectl rollout undo deployment/<name> -n <ns>
kubectl auth can-i create deployments --as=system:serviceaccount:dev:ci-sa -n dev
kubectl run netdebug --rm -it --image=busybox:1.36 -- nslookup <service>.<ns>.svc.cluster.local
```

### 3.5 Senior Interview Q&A
1. **Q: Service exists, Pods are `Running`, yet traffic fails — what do you check first?**  
   *A:* `kubectl get endpoints <svc>`! Empty endpoints usually mean **label selector mismatch** or **Readiness Probe failing**.
2. **Q: Difference between Liveness & Readiness probe failure?**  
   *A:* Failing **Readiness** removes the Pod from Service load balancing; failing **Liveness** kills & restarts the container.
3. **Q: How do you safely upgrade a production AKS node pool?**  
   *A:* Configure **PDBs**, anti-affinity across AZs, surge nodes, and verify zero-downtime draining via rolling upgrade.