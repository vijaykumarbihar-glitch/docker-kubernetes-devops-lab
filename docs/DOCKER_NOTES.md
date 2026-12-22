# Docker Complete Notes — Basic to Advanced

> Complete DevOps reference covering **Architecture & Fundamentals**, **Dockerfiles & Compose**, **Storage & Networking**, **Multi-Stage Hardening**, **BuildKit**, and **Production Troubleshooting & Interview Q&A**.

---

## 🟢 Level 1: BASIC (Architecture & Core Commands)

### 1.1 How Docker Works Under the Hood
- **Docker Client (`docker`)**: CLI sending REST commands to the daemon.
- **Docker Daemon (`dockerd`)**: Builds images, manages networks/volumes & delegates execution.
- **`containerd` + `runc`**: Actually creates isolated Linux processes using:
  - **Namespaces**: Isolate PID, Network (`net`), Mount (`mnt`), Hostname (`uts`), Users (`user`).
  - **Cgroups (Control Groups)**: Limit CPU, Memory, I/O, and PIDs per container.

### 1.2 Lifecycle Commands
```bash
docker version && docker info
docker pull nginx:1.27-alpine
docker run -d --name web -p 8080:80 nginx:1.27-alpine
docker ps -a
docker logs -f --tail 100 web
docker exec -it web sh
docker pause web / docker unpause web
docker stop web && docker rm web
```

### 1.3 `CMD` vs `ENTRYPOINT` & `COPY` vs `ADD`
- **`ENTRYPOINT`**: Fixed executable (e.g., `["python", "server.py"]`).
- **`CMD`**: Default arguments (easily overridden at `docker run`).
- **`COPY` vs `ADD`**: Always prefer **`COPY`**; use `ADD` only to auto-extract local tar archives.
- **Exec form vs Shell form**: Prefer **exec form** (`["python", "app.py"]`) so PID 1 receives `SIGTERM` directly for graceful shutdown!

---

## 🟡 Level 2: INTERMEDIATE (Caching, Networking, Volumes & Compose)

### 2.1 Optimizing Layers & `.dockerignore`
```dockerfile
# Order instructions from least-changed → most-changed!
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```
Always create `.dockerignore` excluding `.git`, `.env`, `*.tfstate`, `*.pem`, `node_modules`, `__pycache__`.

### 2.2 Networks & Storage
| Feature | Option | Best Use Case |
| :--- | :--- | :--- |
| Network | User-defined `bridge` | Automatic container DNS discovery (`http://api:8080`) |
| Network | `host` | Low-latency host-level tools (reduces isolation) |
| Network | `none` | Air-gapped / no network |
| Storage | Named Volume | Persistent DB / stateful app data |
| Storage | Bind Mount | Local dev live code reload |
| Storage | `tmpfs` | Sensitive temp files / writable dir on read-only FS |

### 2.3 Docker Compose Essentials
```bash
docker compose up --build -d
docker compose ps
docker compose logs -f api
docker compose exec api sh
docker compose down -v   # WARNING: -v deletes named volumes!
```

---

## 🔴 Level 3: ADVANCED (Security Hardening, CI/CD & Debugging)

### 3.1 Production Container Hardening Checklist
- **Multi-stage build**: Separate build tools/compilers from runtime stage (cuts image size 60–90%).
- **Minimal / Distroless base**: Fewer packages = fewer CVEs.
- **Non-root `USER`**: Run as unprivileged UID (`useradd -r appuser`).
- **Read-only root FS**: `read_only: true` (+ `tmpfs: [/tmp]` if needed).
- **Drop capabilities**: `cap_drop: ["ALL"]` + `no-new-privileges:true`.
- **Resource limits**: Always bound CPU/memory so one runaway container doesn't starve the host.
- **Scan & Sign**: Scan with **Trivy** (`CRITICAL,HIGH`), detect leaked secrets with **TruffleHog**, pin digests/versions (never `:latest` in Prod!).
- **BuildKit secret mounts**: Never pass secrets as `ARG`/`ENV` (they leak in `docker history`!). Use `RUN --mount=type=secret,id=mysecret ...`.

### 3.2 Advanced Troubleshooting Playbook
| Exit Code / Symptom | Meaning | Fix |
| :--- | :--- | :--- |
| **Exit 0** | Process finished cleanly | Check if app runs in foreground (not daemonized!) |
| **Exit 1** | App runtime error | Inspect `docker logs` |
| **Exit 125/126/127** | Docker/permission/command not found | Fix entrypoint path or `+x` bit |
| **Exit 137** | **SIGKILL / OOMKilled** | Check memory limit or leak (`docker inspect`) |
| **Exit 143** | **SIGTERM** (graceful stop) | Normal stop or K8s eviction |

```bash
docker inspect <c> --format '{{.State.OOMKilled}} | Exit={{.State.ExitCode}}'
docker history --no-trunc myapp:1.0
docker stats
docker system df
```

### 3.3 Top Interview Q&A
1. **Why is PID 1 special inside a container?** Linux doesn't apply default signal handlers to PID 1. Using exec form or `tini` ensures `SIGTERM` triggers graceful shutdown instead of hanging until `SIGKILL`.
2. **How do you slim a 1.2 GB image to 120 MB?** Multi-stage builds, `slim`/`alpine`/distroless base, `.dockerignore`, clean package caches in the same `RUN` layer (`&& rm -rf /var/lib/apt/lists/*`).
3. **Why never use `ARG` or `ENV` for secrets during build?** Both remain permanently embedded in image layer metadata and `docker history`.