# Docker Three-Tier Networking Lab

A class-standard DevOps project demonstrating containerized frontend, backend, and database services with Docker Compose and custom bridge networks.

## Learning Objectives

- Understand frontend, application, and data-tier separation.
- Configure private and public Docker networks.
- Use environment variables and initialization scripts.
- Add service health checks and restart policies.
- Verify communication using Docker DNS and HTTP APIs.
- Operate and troubleshoot a persistent multi-container stack.

## Architecture

```text
Browser
  |
  | HTTP :8080
  v
Nginx Frontend
  | frontend-network
  v
Flask API + Gunicorn
  | backend-network (internal)
  v
MySQL 8.0
```

- `frontend-network` connects the browser-facing frontend and backend.
- `backend-network` is internal and connects only the backend and MySQL.
- MySQL is not published to the host.
- Docker Compose DNS resolves `frontend`, `backend`, and `mysql` by service name.

## Project Structure

```text
.
├── backend/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── nginx.conf
│   └── Dockerfile
├── mysql/
│   └── init.sql
├── docker-compose.yml
├── .env.example
└── README.md
```

## Setup

Copy the example environment file and replace the sample passwords:

```bash
cp .env.example .env
```

Start the complete stack:

```bash
docker compose up --build -d
```

Open the application:

- UI: http://localhost:8080
- Frontend health: http://localhost:8080/health
- Backend API: http://localhost:8080/api/
- Database readiness: http://localhost:8080/api/ready

View service status:

```bash
docker compose ps
docker compose logs -f
```

Stop the stack while retaining database data:

```bash
docker compose down
```

Reset the database volume:

```bash
docker compose down -v
```

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/` | Backend information |
| GET | `/api/health` | Process health |
| GET | `/api/ready` | Database readiness |
| GET | `/api/db` | List employees |
| POST | `/api/employees` | Add an employee |

Example POST request:

```bash
curl -X POST http://localhost:8080/api/employees \
  -H 'Content-Type: application/json' \
  -d '{"name":"Student One"}'
```

## Docker Networking Exercises

1. List networks and containers:

```bash
docker network ls
docker compose ps
docker network inspect add_user_network_02_frontend-network
docker network inspect add_user_network_02_backend-network
```

2. Confirm that frontend and backend share a network:

```bash
docker compose exec frontend wget -qO- http://backend:5000/health
```

3. Confirm that MySQL is reachable from the backend:

```bash
docker compose exec backend python -c "import socket; print(socket.gethostbyname('mysql'))"
```

4. Confirm that MySQL is not exposed on the host:

```bash
ss -ltn | grep 3306 || true
```

## Validation

Validate the Compose model:

```bash
docker compose config
```

Check container health:

```bash
docker compose ps
```

Test each tier:

```bash
curl -fsS http://localhost:8080/health
curl -fsS http://localhost:8080/api/health
curl -fsS http://localhost:8080/api/ready
curl -fsS http://localhost:8080/api/db
```

## Troubleshooting

| Symptom | Check |
|---|---|
| Frontend cannot load | `docker compose ps frontend` and `docker compose logs frontend` |
| Backend is unhealthy | `docker compose logs backend`; verify database credentials |
| Database is unhealthy | `docker compose logs mysql`; reset with `docker compose down -v` if initialization needs to rerun |
| Port 8080 is in use | Set `FRONTEND_PORT=8090` in `.env`, then recreate the stack |
| Database data appears stale | Remove the `mysql-data` volume only when a clean reset is intended |

## Production Notes

This project is for classroom and local development use. For production, additionally add image vulnerability scanning, least-privilege database users, Docker secrets or a secrets manager, TLS termination, centralized logging, resource limits, and a CI/CD pipeline.
