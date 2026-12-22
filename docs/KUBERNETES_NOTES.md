# Kubernetes Complete DevOps Notes

## 1. Architecture Overview
### Control Plane
- **kube-apiserver**: Front door for all REST requests & authN/authZ
- **etcd**: Distributed key-value store holding entire cluster state
- **kube-scheduler**: Assigns unscheduled Pods to suitable Nodes
- **kube-controller-manager**: Reconciles desired vs. actual state (Deployments, ReplicaSets, Nodes)
- **cloud-controller-manager**: Integrates with Azure (AKS load balancers, routes, disks)

### Worker Node
- **kubelet**: Node agent ensuring containers inside Pods are healthy
- **kube-proxy**: Manages Service virtual IPs / iptables / IPVS rules
- **Container Runtime**: `containerd` / CRI-O

## 2. Core Workloads
| Object | Use Case |
| :--- | :--- |
| **Pod** | Smallest deployable unit (1+ tightly coupled containers sharing IP & volumes) |
| **Deployment** | Stateless apps with rolling updates, rollbacks & scaling |
| **StatefulSet** | Stateful apps (DBs, Kafka) needing stable hostnames & ordered storage |
| **DaemonSet** | Runs one Pod per Node (log agents, Prometheus node-exporter, CNI) |
| **Job / CronJob** | One-off batch tasks / scheduled jobs |

## 3. Probes, Resources & Scaling
- **Liveness Probe**: Restarts container if app is deadlocked/unhealthy
- **Readiness Probe**: Controls whether Pod receives Service traffic
- **Startup Probe**: Protects slow-starting apps from early liveness kills
- **Requests vs Limits**: Requests guide scheduling; exceeding memory limit causes **OOMKilled (exit 137)**; CPU limit causes throttling
- **HPA (HorizontalPodAutoscaler)**: Scales Pod replicas based on CPU/memory/custom metrics

## 4. Networking & Security
- **Service Types**: `ClusterIP` (internal), `NodePort` (static node port), `LoadBalancer` (cloud LB), `ExternalName` (DNS alias)
- **Ingress**: L7 HTTP/HTTPS routing, TLS termination, path/host rules
- **ConfigMap vs Secret**: Plain config vs base64-encoded sensitive data (use **Azure Key Vault CSI Driver** / External Secrets in production)
- **RBAC**: `Role`/`ClusterRole` (permissions) + `RoleBinding`/`ClusterRoleBinding` (who gets them)
- **NetworkPolicy**: L3/L4 firewall rules controlling Pod ingress/egress
- **SecurityContext**: `runAsNonRoot`, `readOnlyRootFilesystem`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`

## 5. Essential Troubleshooting Commands
```bash
# Cluster & Context
kubectl cluster-info
kubectl get nodes -o wide
kubectl config get-contexts

# Inspect & Debug Pods
kubectl get pods -A
kubectl describe pod <pod> -n <ns>
kubectl logs <pod> -n <ns> --previous
kubectl exec -it <pod> -n <ns> -- sh
kubectl get events -n <ns> --sort-by='.lastTimestamp'

# Rollouts & Kustomize
kubectl rollout status deployment/<name> -n <ns>
kubectl rollout undo deployment/<name> -n <ns>
kubectl kustomize k8s/overlays/prod
kubectl apply -k k8s/overlays/prod
```

## 6. CrashLoopBackOff Debug Flow
1. `kubectl describe pod` → check Events, OOMKilled, image pull errors, probe failures
2. `kubectl logs --previous` → inspect last crash stack trace
3. Verify `ConfigMap` / `Secret` keys, `ports`, and `resources`
4. Check `NetworkPolicy` or DNS (`nslookup`) if dependency calls fail