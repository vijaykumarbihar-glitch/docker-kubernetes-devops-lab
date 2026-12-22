# Docker Complete DevOps Notes

## 1. Core Concepts
- **Image**: Immutable layered template built from a `Dockerfile`.
- **Container**: Running instance of an image with isolated PID, network, mount & UTS namespaces + cgroups limits.
- **Layer Caching**: Order `Dockerfile` instructions from least-frequently changed (OS packages, dependencies) to most-frequently changed (app source code).
- **CMD vs ENTRYPOINT**: `ENTRYPOINT` sets the main executable; `CMD` provides default arguments that can be overridden at `docker run`.
- **ADD vs COPY**: Prefer `COPY` (explicit & predictable). Use `ADD` only when intentionally extracting local tarballs.

## 2. Networking & Storage
| Type | Use Case |
| :--- | :--- |
| **Bridge (default / user-defined)** | Containers on same host; user-defined bridges provide automatic DNS name resolution |
| **Host** | Shares host network stack (high perf, low isolation — avoid unless required) |
| **None** | Complete network isolation |
| **Bind Mount** | Maps host directory directly into container (dev) |
| **Named Volume** | Docker-managed persistent data (preferred for stateful containers) |
| **tmpfs** | In-memory only (sensitive temporary files, read-only root FS) |

## 3. Production Security Hardening Checklist
- Use **multi-stage builds** + slim / distroless base images
- Run as a **non-root `USER`**
- Set `read_only: true` root filesystem where possible
- Drop unnecessary Linux capabilities (`cap_drop: [ALL]`)
- Enable `no-new-privileges:true`
- Never bake secrets into images or `ENV` instructions (scan with **TruffleHog** / **Trivy**)
- Pin image tags/digests instead of `:latest`

## 4. Essential Cheat Sheet
```bash
# Build & Inspect
docker build -t myapp:1.0 .
docker images
docker history myapp:1.0

# Run & Debug
docker run -d --name api -p 8080:8080 --read-only myapp:1.0
docker ps -a
docker logs -f --tail 100 api
docker exec -it api sh
docker inspect api
docker stats

# Cleanup
docker system df
docker system prune -af --volumes
```

## 5. Common Interview Questions
1. **Image vs Container?** Image is read-only layered blueprint; container adds a thin writable layer + runtime isolation.
2. **How do you reduce Docker image size?** Multi-stage builds, alpine/slim/distroless base, `.dockerignore`, combine `RUN` cleanup in one layer.
3. **Why shouldn't containers run as root?** A container breakout would grant root privileges on the host node.
4. **Difference between `docker stop` and `docker kill`?** `stop` sends `SIGTERM` (graceful shutdown, then `SIGKILL` after timeout); `kill` sends `SIGKILL` immediately.