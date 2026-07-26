# Fleet and Transportation Management System

FTMS is a bounded subsystem of a larger Hotel and Restaurant Management System. This repository contains only the FTMS modular monolith and its telemetry simulator.

Milestone 1 implements a pilot-ready vertical slice with seeded and simulated data:

```text
Simulator -> FastAPI -> PostgreSQL/PostGIS -> latest-status API -> React
```

Authentication, WebSockets, maps, physical devices, analytics, optimization, ETL, production deployment, and cross-subsystem implementation are explicitly deferred.

## Prerequisites

- Docker Desktop with Linux containers and Docker Compose v2
- Windows users: WSL 2 backend enabled in Docker Desktop
- Node.js 24 only when running frontend checks outside Docker
- Python 3.12 only when running Python checks outside Docker

No global Python or Node packages are required when using Compose.

## Start the development environment

Create an ignored local environment file:

```powershell
Copy-Item .env.example .env
```

The example credentials are development-only; change them before sharing an environment.

Build and start the database, migrations, role bootstrap, seed, API, and frontend:

```powershell
docker compose up --build -d
docker compose ps
```

Open `http://localhost:5173`. The database is intentionally not published to the host.

Submit one simulated event:

```powershell
docker compose --profile simulator run --rm simulator
```

Stop containers while retaining telemetry:

```powershell
docker compose down
```

`docker compose down --volumes` permanently removes the local database and must be used only for an intentional clean reset.

## Validation

Backend unit tests:

```powershell
docker compose run --rm --no-deps backend pytest tests/unit
```

PostgreSQL/PostGIS integration tests create an isolated temporary database, migrate it, apply runtime-role grants, test it, and remove it:

```powershell
docker compose up -d db
docker compose run --rm -e FTMS_RUN_INTEGRATION=1 migrate pytest -m integration
```

Simulator tests:

```powershell
docker compose --profile simulator run --rm --no-deps simulator pytest
```

Frontend checks:

```powershell
docker compose run --rm --no-deps frontend npm run lint
docker compose run --rm --no-deps frontend npm test
docker compose run --rm --no-deps frontend npm run build
```

Full vertical-slice browser test:

```powershell
docker compose --profile e2e run --rm e2e
```

## Database roles and existing volumes

Alembic and demo seeding use `ftms_owner`. FastAPI uses `ftms_app`, which can read vehicles and read/insert telemetry but cannot update or delete raw telemetry.

The role-bootstrap job reconciles the runtime password and privileges on every start without replacing data. Changing the owner password in `.env` does not change the owner password inside an existing PostgreSQL volume; rotate it administratively or perform an intentional local-volume reset.

## Documentation

- [Architecture](docs/architecture.md)
- [Telemetry API v1](docs/api/telemetry-v1.md)
- [ADR 0001: Modular monolith](docs/decisions/0001-modular-monolith.md)
