# Smart Shipment Management System

A cloud-deployed logistics backend built using FastAPI,
asynchronous SQLAlchemy, PostgreSQL and Redis.

## Live Demo

- API: https://smart-shipment.onrender.com
- Swagger: https://smart-shipment.onrender.com/docs
- Repository: https://github.com/Jerin34/Smart-Shipment-

## Problem Statement

Logistics companies need an efficient system to manage
shipments, allocate delivery agents based on availability
and capacity, track delivery progress and monitor
operational performance.

This project provides a centralized backend to manage
the entire shipment lifecycle.

## Features

- JWT authentication and Argon2 password hashing
- Role-based access control
- Customer shipment creation and management
- Delivery agent management
- Smart shipment allocation based on city and workload
- Delivery agent capacity management
- Shipment lifecycle validation
- Public and private shipment tracking
- Redis caching and cache invalidation
- API rate limiting
- Background notification tasks
- Overdue shipment monitoring
- Administrative analytics
- Audit logging
- Automated testing
- Docker containerization
- GitHub Actions CI pipeline

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | Async SQLAlchemy |
| Database Driver | asyncpg |
| Migrations | Alembic |
| Validation | Pydantic |
| Authentication | JWT, Argon2 |
| Caching | Redis |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |
| Registry | GitHub Container Registry |
| Deployment | Render |
| Cloud Database | Neon PostgreSQL |

## Architecture

Client
  -> FastAPI Router
  -> Service Layer
  -> Repository Layer
  -> PostgreSQL

FastAPI also communicates with Redis for caching
and rate limiting.

## User Roles

- ADMIN: Manages delivery agents, allocation and analytics.
- CUSTOMER: Creates, manages and tracks shipments.
- DELIVERY_AGENT: Updates assigned shipment statuses.

## Shipment Lifecycle

CREATED -> ASSIGNED -> PICKED_UP -> IN_TRANSIT
-> OUT_FOR_DELIVERY -> DELIVERED

Additional terminal states:

- FAILED
- CANCELLED

## Database Models

- Users
- Delivery Agents
- Shipments
- Shipment Assignments
- Tracking Events
- Audit Logs

## Run Locally with Docker

Clone the repository:

```bash
git clone https://github.com/Jerin34/Smart-Shipment-.git
cd Smart-Shipment-
```

Generate development credentials:

```bash
printf 'POSTGRES_PASSWORD=%s\nJWT_SECRET_KEY=%s\n' \
  "$(openssl rand -hex 24)" \
  "$(openssl rand -hex 32)" > .env.compose
```

Build and start dependencies:

```bash
docker compose --env-file .env.compose build api
docker compose --env-file .env.compose up -d --wait postgres redis
```

Apply migrations:

```bash
docker compose --env-file .env.compose run --rm api alembic upgrade head
```

Start the application:

```bash
docker compose --env-file .env.compose up -d api
```

Open http://localhost:8000/docs.

## Automated Testing

```bash
python -m pytest
```

The project has previously passed 26 unit tests
and 6 API integration tests.

## Health Monitoring

- GET /health
- GET /health/db
- GET /health/redis

## CI Pipeline

GitHub Actions automatically:

1. Installs dependencies.
2. Executes automated tests.
3. Builds the Docker image.
4. Starts PostgreSQL and Redis.
5. Applies database migrations.
6. Verifies application health.
7. Publishes the Docker image to GHCR on main branch pushes.

## Deployment Limitations

The public deployment uses free-tier cloud services.
Cold starts may occur, and background scheduling does
not run continuously while the application is sleeping.

The application is intended as a portfolio demonstration.

## Author

Jerin Benny
