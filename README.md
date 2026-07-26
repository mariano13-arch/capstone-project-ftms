# Fleet and Transportation Management System

FTMS is a bounded subsystem of a larger Hotel and Restaurant Management System. This repository contains only the FTMS modular monolith and its telemetry simulator.

## Milestone 1

Milestone 1 delivers one pilot-ready vertical slice using a seeded demo vehicle and simulated telemetry:

```text
Simulator -> FastAPI -> PostgreSQL/PostGIS -> latest-status API -> React
```

The milestone excludes authentication, WebSockets, maps, physical device integration, analytics, optimization, ETL, and cross-subsystem implementation.

## Repository status

Sprint 0 documentation is established first. Development, test, migration, and Docker Compose commands remain TBD until the corresponding Milestone 1 files are added and validated.

See [Architecture](docs/architecture.md), [Telemetry API v1](docs/api/telemetry-v1.md), and [ADR 0001](docs/decisions/0001-modular-monolith.md).
