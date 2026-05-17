# KCNA Demo: Task Notes App on Kubernetes

This repository is a beginner-friendly end-to-end Kubernetes demo designed for local learning with Docker Desktop Kubernetes.

The application itself is intentionally simple:

- Frontend: React + Vite
- Backend: FastAPI + uvicorn
- Dependency management for Python: uv
- Database: PostgreSQL

The real focus is not the app logic. The real focus is learning how Kubernetes objects work together in a practical project you can run on your own machine.

## What We Are Building

We are building a small Task Notes App with these features:

- Add a task/note
- List tasks/notes
- Delete a task/note
- Backend health endpoint: `/health`
- Backend readiness endpoint: `/ready`

Why this is useful for KCNA learning:

- It shows how a frontend, backend, and database are packaged as containers.
- It shows how Kubernetes Deployments manage Pods.
- It shows how Services give stable networking inside the cluster.
- It shows how ConfigMaps and Secrets inject configuration.
- It shows how a PersistentVolumeClaim keeps database data across Pod restarts.
- It shows why liveness and readiness probes matter.
- It gives you safe commands to inspect, break, fix, scale, and clean up the system.

## Architecture Overview

```mermaid
graph LR
    User["Browser"]
    Ingress["Ingress<br/>taskapp.local"]
    FrontendSvc["frontend-service<br/>ClusterIP Service"]
    FrontendPods["Frontend Pods<br/>Nginx + React"]
    BackendSvc["backend-service<br/>ClusterIP Service"]
    BackendPods["Backend Pods<br/>FastAPI"]
    PostgresSvc["postgres-service<br/>ClusterIP Service"]
    PostgresPod["Postgres Pod"]
    PVC["PersistentVolumeClaim<br/>postgres-pvc"]

    User --> Ingress
    Ingress --> FrontendSvc
    FrontendSvc --> FrontendPods
    FrontendPods --> BackendSvc
    BackendSvc --> BackendPods
    BackendPods --> PostgresSvc
    PostgresSvc --> PostgresPod
    PostgresPod --> PVC
```

## Kubernetes Request Flow

```mermaid
graph LR
    Browser["Browser"] -->|GET /| Ingress["Ingress"]
    Ingress --> FrontendService["frontend-service"]
    FrontendService --> FrontendPod["Frontend Pod"]
    FrontendPod -->|GET /api/tasks| BackendService["backend-service"]
    BackendService --> BackendPod["Backend Pod"]
    BackendPod -->|SQL| PostgresService["postgres-service"]
    PostgresService --> PostgresPod["Postgres Pod"]
```

## Deployment to Pod Relationship

```mermaid
graph TD
    Deployment["Deployment<br/>backend"]
    ReplicaSet["ReplicaSet<br/>created by Deployment"]
    Pod1["Backend Pod 1"]
    Pod2["Backend Pod 2"]

    Deployment --> ReplicaSet
    ReplicaSet --> Pod1
    ReplicaSet --> Pod2
```

## ConfigMap and Secret Injection

```mermaid
graph LR
    ConfigMap["ConfigMap<br/>APP_ENV DB_HOST DB_PORT DB_NAME"]
    Secret["Secret<br/>DB_USER DB_PASSWORD POSTGRES_USER POSTGRES_PASSWORD"]
    BackendPod["Backend Pod"]
    PostgresPod["Postgres Pod"]

    ConfigMap --> BackendPod
    Secret --> BackendPod
    ConfigMap --> PostgresPod
    Secret --> PostgresPod
```

If your Markdown viewer still does not render Mermaid, the issue is the viewer rather than the diagram syntax. GitHub and recent VS Code Markdown previews usually support Mermaid, but some local viewers do not.

## Kubernetes Object Map

| Kubernetes object | File | What it does | Real-world meaning |
| --- | --- | --- | --- |
| Namespace | `k8s/00-namespace.yaml` | Creates an isolated workspace called `k8s-kcna-demo` | A project boundary inside the cluster |
| ConfigMap | `k8s/01-configmap.yaml` | Stores non-secret app settings like `DB_HOST` and `APP_ENV` | Shared configuration for apps |
| Secret | `k8s/02-secret.yaml` | Stores demo database credentials | Sensitive values, but still only base64 encoded |
| PersistentVolumeClaim | `k8s/03-postgres-pvc.yaml` | Requests persistent storage for PostgreSQL | Durable disk request for stateful data |
| Deployment | `k8s/04-postgres-deployment.yaml` | Runs PostgreSQL as a managed Pod | A controlled way to keep the database container running |
| Service | `k8s/05-postgres-service.yaml` | Gives PostgreSQL a stable name: `postgres-service` | Stable internal network endpoint |
| Deployment | `k8s/06-backend-deployment.yaml` | Runs FastAPI backend Pods with probes and resources | Managed API layer |
| Service | `k8s/07-backend-service.yaml` | Gives backend a stable name: `backend-service` | Internal API endpoint for frontend and debugging |
| Deployment | `k8s/08-frontend-deployment.yaml` | Runs React app served by nginx | Managed web UI layer |
| Service | `k8s/09-frontend-service.yaml` | Exposes the frontend inside the cluster | Stable frontend endpoint |
| Ingress | `k8s/10-ingress.yaml` | Routes `taskapp.local` traffic to the frontend Service | Entry point from browser into the cluster |
| ResourceQuota | `k8s/11-resource-quota.yaml` | Limits total resource usage in the namespace | Basic guardrails for a team or project space |
| LimitRange | `k8s/12-limit-range.yaml` | Sets default container requests/limits if omitted | Baseline resource policy |
| Cleanup notes | `k8s/99-cleanup.md` | Shows removal commands | Operational cleanup guide |

## Project Structure

```text
k8s-kcna-demo/
├── AGENTS.md
├── README.md
├── docker-compose.yml
├── .gitignore
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .python-version
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── db.py
│   │   └── models.py
│   └── README.md
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       └── style.css
└── k8s/
    ├── 00-namespace.yaml
    ├── 01-configmap.yaml
    ├── 02-secret.yaml
    ├── 03-postgres-pvc.yaml
    ├── 04-postgres-deployment.yaml
    ├── 05-postgres-service.yaml
    ├── 06-backend-deployment.yaml
    ├── 07-backend-service.yaml
    ├── 08-frontend-deployment.yaml
    ├── 09-frontend-service.yaml
    ├── 10-ingress.yaml
    ├── 11-resource-quota.yaml
    ├── 12-limit-range.yaml
    └── 99-cleanup.md
```

## Prerequisites

Required:

- Docker Desktop
- Kubernetes enabled in Docker Desktop
- `kubectl`
- Docker CLI
- `uv` for local backend development

Optional:

- NGINX Ingress Controller for Docker Desktop Kubernetes

Check your cluster first:

```bash
kubectl cluster-info
kubectl get nodes
kubectl config current-context
```

You want the current context to point to your local Docker Desktop cluster.

## Step-by-Step Setup

### 1. Build the local Docker images

Docker Desktop Kubernetes can use images built by your local Docker daemon.

It is also a good idea to pre-pull the PostgreSQL base image once so the cluster does not need to fetch it during Pod startup:

```bash
docker pull postgres:16-alpine
```

```bash
docker build -t k8s-kcna-demo-backend:local ./backend
docker build -t k8s-kcna-demo-frontend:local ./frontend
```

### 2. Apply the Kubernetes manifests

```bash
kubectl apply -f k8s/
```

### 3. Inspect what Kubernetes created

```bash
kubectl get all -n k8s-kcna-demo
kubectl get ingress -n k8s-kcna-demo
kubectl get pvc -n k8s-kcna-demo
```

Useful follow-up commands:

```bash
kubectl get pods -n k8s-kcna-demo -o wide
kubectl get deployments -n k8s-kcna-demo
kubectl get services -n k8s-kcna-demo
```

## Backend Local Development with uv

The backend uses `uv` for dependency management and command execution.

Important distinction:

- `uv` manages dependencies and runs commands.
- `uvicorn` is still the ASGI server that actually runs FastAPI.

### Sync dependencies

```bash
cd backend
uv sync
```

### Run the backend with auto-reload

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Add a new Python package

```bash
uv add <package-name>
```

### Regenerate the lock file

```bash
uv lock
```

### Run Python inside the project environment

```bash
uv run python
```

The backend expects these environment variables:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

## Optional Local Run with Docker Compose

Docker Compose is included only as an optional convenience. Kubernetes is the main focus of this project.

Run the stack:

```bash
docker compose up --build
```

Access it at:

- Frontend: `http://localhost:8080`
- Backend API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

## How to Access the App

You have three practical options.

### Option 1: Port-forward the frontend Service

This is the easiest option if you do not want to use Ingress yet.

```bash
kubectl port-forward svc/frontend-service 8080:80 -n k8s-kcna-demo
```

Open:

```text
http://localhost:8080
```

### Option 2: Port-forward the backend Service for API testing

This is useful when you want to test the API directly with a browser or `curl`.

```bash
kubectl port-forward svc/backend-service 8000:8000 -n k8s-kcna-demo
```

Test endpoints:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/ready
curl http://localhost:8000/api/tasks
```

### Option 3: Use Ingress with `taskapp.local`

This is closer to how real applications are exposed.

First, make sure an nginx Ingress controller is available in Docker Desktop Kubernetes.

Then add this line to the Windows hosts file:

```text
127.0.0.1 taskapp.local
```

Windows hosts file path:

```text
C:\Windows\System32\drivers\etc\hosts
```

After that, open:

```text
http://taskapp.local
```

Check Ingress status:

```bash
kubectl get ingress -n k8s-kcna-demo
kubectl describe ingress task-notes-ingress -n k8s-kcna-demo
```

## Practical Kubernetes Learning Exercises

These exercises are the main value of the repository.

### 1. List Pods

```bash
kubectl get pods -n k8s-kcna-demo
```

What to notice:

- PostgreSQL should have one Pod.
- Backend starts with two replicas.
- Frontend starts with one replica.
- Pod names include a Deployment-generated suffix.

### 2. Describe a Pod

Pick any Pod name from `kubectl get pods`.

```bash
kubectl describe pod <pod-name> -n k8s-kcna-demo
```

What to notice:

- Labels
- Container image
- Environment variables
- Readiness and liveness probes
- Events at the bottom

### 3. Read logs

Backend logs:

```bash
kubectl logs deployment/backend -n k8s-kcna-demo
```

Follow logs live:

```bash
kubectl logs deployment/backend -n k8s-kcna-demo -f
```

PostgreSQL logs:

```bash
kubectl logs deployment/postgres -n k8s-kcna-demo
```

### 4. Exec into a backend Pod

Find a backend Pod:

```bash
kubectl get pods -n k8s-kcna-demo -l component=backend
```

Open a shell:

```bash
kubectl exec -it <backend-pod-name> -n k8s-kcna-demo -- sh
```

Inside the container, try:

```sh
printenv | sort
wget -qO- http://127.0.0.1:8000/health
wget -qO- http://127.0.0.1:8000/ready
```

### 5. Scale the backend to 3 replicas

```bash
kubectl scale deployment/backend --replicas=3 -n k8s-kcna-demo
kubectl get pods -n k8s-kcna-demo -l component=backend -w
```

What to notice:

- The Deployment creates more Pods.
- The Service does not change its name.
- Clients still talk to `backend-service`, not individual Pods.

### 6. Rollout restart the backend

```bash
kubectl rollout restart deployment/backend -n k8s-kcna-demo
kubectl rollout status deployment/backend -n k8s-kcna-demo
```

What to notice:

- Pods restart gradually.
- This is a rolling update.
- Kubernetes avoids taking all replicas down at once.

### 7. Check rollout history

```bash
kubectl rollout history deployment/backend -n k8s-kcna-demo
kubectl rollout history deployment/frontend -n k8s-kcna-demo
```

This helps you inspect Deployment revisions.

### 8. Intentionally break the DB password and observe failure

Change the Secret to a wrong password.

First inspect the current Secret:

```bash
kubectl get secret task-notes-secret -n k8s-kcna-demo -o yaml
```

Then edit it:

```bash
kubectl edit secret task-notes-secret -n k8s-kcna-demo
```

Replace `DB_PASSWORD` with a different base64 value. Example:

```text
d3JvbmdwYXNzd29yZA==
```

Restart backend Pods so they pick up the changed Secret:

```bash
kubectl rollout restart deployment/backend -n k8s-kcna-demo
```

Observe:

```bash
kubectl get pods -n k8s-kcna-demo
kubectl describe pod <backend-pod-name> -n k8s-kcna-demo
kubectl logs deployment/backend -n k8s-kcna-demo
```

What to notice:

- `/ready` should fail.
- The Pod may stay unready.
- Kubernetes will keep trying to run the container, but the app cannot connect to PostgreSQL.

Then restore the original Secret values from `k8s/02-secret.yaml` and restart the backend again.

### 9. Delete a backend Pod and watch Kubernetes recreate it

```bash
kubectl get pods -n k8s-kcna-demo -l component=backend
kubectl delete pod <backend-pod-name> -n k8s-kcna-demo
kubectl get pods -n k8s-kcna-demo -l component=backend -w
```

What to notice:

- You deleted a Pod, not the Deployment.
- The Deployment notices the missing replica and creates a replacement Pod.

### 10. Change the ConfigMap and redeploy

Edit the ConfigMap:

```bash
kubectl edit configmap task-notes-config -n k8s-kcna-demo
```

For example, change:

```text
APP_ENV: kubernetes
```

to:

```text
APP_ENV: workshop
```

Then restart the backend Deployment so environment variables are reloaded:

```bash
kubectl rollout restart deployment/backend -n k8s-kcna-demo
```

Verify from inside a Pod:

```bash
kubectl exec -it <backend-pod-name> -n k8s-kcna-demo -- sh
printenv APP_ENV
```

### 11. Inspect the Secret

```bash
kubectl get secret task-notes-secret -n k8s-kcna-demo -o yaml
```

Decode a value manually:

```bash
kubectl get secret task-notes-secret -n k8s-kcna-demo -o jsonpath='{.data.DB_USER}'
```

Base64 decode it locally.

PowerShell example:

```powershell
[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("dGFza3VzZXI="))
```

Learning point:

- Kubernetes Secret values are not plain text in YAML output.
- But base64 is not real encryption.

### 12. Inspect the PVC

```bash
kubectl get pvc -n k8s-kcna-demo
kubectl describe pvc postgres-pvc -n k8s-kcna-demo
```

What to notice:

- Status should become `Bound`.
- The Postgres Pod mounts that claim for data persistence.

### 13. Check readiness and liveness behavior

Backend probe endpoints:

- Liveness: `/health`
- Readiness: `/ready`

Test through port-forward:

```bash
kubectl port-forward svc/backend-service 8000:8000 -n k8s-kcna-demo
curl http://localhost:8000/health
curl http://localhost:8000/ready
```

Why this matters:

- Liveness answers: should Kubernetes restart this container?
- Readiness answers: should this Pod receive traffic yet?

## Labels and Selectors in This Demo

Labels help Kubernetes group related objects.

Common labels used here:

- `app: task-notes`
- `component: frontend`
- `component: backend`
- `component: database`

Example:

```bash
kubectl get pods -n k8s-kcna-demo -l app=task-notes
kubectl get pods -n k8s-kcna-demo -l component=backend
```

Services use selectors to decide which Pods receive traffic.

## Rolling Updates and Scaling

The backend Deployment explicitly uses a rolling update strategy:

- `maxUnavailable: 1`
- `maxSurge: 1`

That means Kubernetes can create one extra Pod during an update and take down at most one old Pod at a time.

Scale commands:

```bash
kubectl scale deployment/backend --replicas=3 -n k8s-kcna-demo
kubectl scale deployment/frontend --replicas=2 -n k8s-kcna-demo
```

## Port-Forward as an Ingress Alternative

If Ingress is not working yet, use port-forward.

Frontend:

```bash
kubectl port-forward svc/frontend-service 8080:80 -n k8s-kcna-demo
```

Backend:

```bash
kubectl port-forward svc/backend-service 8000:8000 -n k8s-kcna-demo
```

This is normal for local debugging.

## Troubleshooting

### Wrong kubectl context

Symptoms:

- Resources are missing.
- You are talking to the wrong cluster.

Check:

```bash
kubectl config current-context
kubectl cluster-info
```

Switch to Docker Desktop context if needed.

### Images not found

Symptoms:

- Pod cannot start.
- Kubernetes cannot find `k8s-kcna-demo-backend:local` or `k8s-kcna-demo-frontend:local`.

Fix:

```bash
docker build -t k8s-kcna-demo-backend:local ./backend
docker build -t k8s-kcna-demo-frontend:local ./frontend
```

Also verify the Deployment uses `imagePullPolicy: IfNotPresent`.

### Pod stuck in `ImagePullBackOff`

Cause:

- Wrong image name.
- Local image not built.
- Kubernetes trying to pull an image that only exists locally.
- Registry download failed partway through, for example with `unexpected EOF`.

Inspect:

```bash
kubectl describe pod <pod-name> -n k8s-kcna-demo
```

If the failing image is PostgreSQL in this demo, pre-pull it locally and then recreate the Pod:

```bash
docker pull postgres:16-alpine
kubectl delete pod -n k8s-kcna-demo -l component=database
```

### Pod stuck in `CrashLoopBackOff`

Cause examples:

- Bad environment variables
- Database connection failure
- Broken startup command

Inspect:

```bash
kubectl logs <pod-name> -n k8s-kcna-demo --previous
kubectl describe pod <pod-name> -n k8s-kcna-demo
```

### Ingress not working

Check:

```bash
kubectl get ingress -n k8s-kcna-demo
kubectl describe ingress task-notes-ingress -n k8s-kcna-demo
kubectl get pods -A
```

Common causes:

- No nginx Ingress controller installed
- Missing Windows hosts file entry
- Wrong `ingressClassName`

### Database connection failed

Check backend logs:

```bash
kubectl logs deployment/backend -n k8s-kcna-demo
```

Check PostgreSQL status:

```bash
kubectl get pods -n k8s-kcna-demo -l component=database
kubectl logs deployment/postgres -n k8s-kcna-demo
```

Check config values:

```bash
kubectl get configmap task-notes-config -n k8s-kcna-demo -o yaml
kubectl get secret task-notes-secret -n k8s-kcna-demo -o yaml
```

### PVC pending

Check:

```bash
kubectl get pvc -n k8s-kcna-demo
kubectl describe pvc postgres-pvc -n k8s-kcna-demo
```

Possible causes:

- No default StorageClass
- Local Kubernetes storage provisioner not ready

Docker Desktop usually provides a default StorageClass automatically.

### Frontend cannot reach backend API

Check frontend nginx config and backend Service:

```bash
kubectl get svc backend-service -n k8s-kcna-demo
kubectl logs deployment/frontend -n k8s-kcna-demo
```

Also verify backend Pods are ready:

```bash
kubectl get pods -n k8s-kcna-demo -l component=backend
```

### `uv.lock` missing or outdated

Fix from the `backend/` directory:

```bash
uv lock
```

Then rebuild the backend image:

```bash
docker build -t k8s-kcna-demo-backend:local ./backend
```

### `uv sync` failing

Common causes:

- Old `uv` version
- Broken network access
- Python version mismatch

Check:

```bash
uv --version
cd backend
uv sync
```

The backend expects Python 3.12 because `.python-version` is set to `3.12`.

## Cleanup

Remove everything created by this demo:

```bash
kubectl delete namespace k8s-kcna-demo
```

Check removal progress:

```bash
kubectl get namespace k8s-kcna-demo
```

## Learning Summary

### Container vs Pod

- A container is the running application image.
- A Pod is the smallest deployable unit in Kubernetes and usually wraps one container in this demo.

### Pod vs Deployment

- A Pod is one running instance.
- A Deployment manages Pods for you and keeps the desired replica count running.

### Deployment vs Service

- A Deployment creates and updates Pods.
- A Service gives those Pods a stable network name and stable virtual IP.

### ConfigMap vs Secret

- ConfigMap stores non-sensitive configuration.
- Secret stores sensitive values.
- In practice, both are mounted or injected into Pods, but Secrets need stronger handling in real systems.

### Service vs Ingress

- A Service exposes an app inside the cluster.
- An Ingress gives HTTP routing from outside the cluster into Services.

### Volume vs PVC

- A volume is storage mounted into a Pod.
- A PersistentVolumeClaim is a request for persistent storage that Kubernetes can bind.

### Liveness vs Readiness Probe

- Liveness asks whether the container should be restarted.
- Readiness asks whether the Pod is ready to receive traffic.

### uv vs uvicorn

- `uv` manages Python dependencies and runs commands in the project environment.
- `uvicorn` is the web server that actually runs the FastAPI app.

## Most Important Commands

Cluster checks:

```bash
kubectl cluster-info
kubectl get nodes
```

Build images:

```bash
docker build -t k8s-kcna-demo-backend:local ./backend
docker build -t k8s-kcna-demo-frontend:local ./frontend
```

Deploy:

```bash
kubectl apply -f k8s/
kubectl get all -n k8s-kcna-demo
```

Access via port-forward:

```bash
kubectl port-forward svc/frontend-service 8080:80 -n k8s-kcna-demo
kubectl port-forward svc/backend-service 8000:8000 -n k8s-kcna-demo
```

Debug:

```bash
kubectl get pods -n k8s-kcna-demo
kubectl describe pod <pod-name> -n k8s-kcna-demo
kubectl logs deployment/backend -n k8s-kcna-demo
kubectl exec -it <backend-pod-name> -n k8s-kcna-demo -- sh
```

Cleanup:

```bash
kubectl delete namespace k8s-kcna-demo
```
