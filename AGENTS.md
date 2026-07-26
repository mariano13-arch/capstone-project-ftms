# Repository Guidelines

## Scope and Architecture

This monorepo contains only the Fleet and Transportation Management System (FTMS), bounded within a larger Hotel and Restaurant Management System. Do not implement or duplicate other groups' features.

Build FTMS as one modular-monolithic FastAPI application, one PostgreSQL/PostGIS database, a React frontend, and edge IoT. Keep modules and logical database schemas separated. Do not introduce microservices, Kafka, RabbitMQ, Kubernetes, blockchain, or a separate data warehouse.

## Planned Repository Structure

The repository is not scaffolded. When implementation begins, use:

- `frontend/`: React, Vite, and TypeScript.
- `backend/`: Python 3.12, FastAPI, SQLAlchemy, Alembic, and WebSockets.
- `firmware/`: LILYGO T-A7670E R2 GNSS, cellular, LSM6DS3, OBD-II, microSD buffering, and TensorFlow Lite Micro.
- `simulator/`: vehicle and telemetry simulation.
- `analytics/`: lightweight Python ETL, XGBoost fuel/maintenance analysis, and reporting.
- `optimization/`: Google OR-Tools dispatch optimization.
- `docs/`: architecture, API contracts, and decisions.
- `tests/`: cross-component and integration tests.

PostgreSQL 17 with PostGIS must run through Docker Compose.

## Development Commands

No commands exist yet. Build, test, lint, migration, and local-run commands are **TBD until scaffolded**. Document only working commands; never require undocumented global tools.

## Data, AI, and Integration Rules

Keep real-time telemetry ingestion separate from batch ETL. Preserve raw telemetry as immutable source data; store validated transformations separately. Never replace raw values with cleaned values.

AI classifications, predictions, and dispatch recommendations must allow human confirmation or override. The device owns acquisition, offline buffering, and edge classification.

Future cross-subsystem integration must use documented, versioned APIs. Never access another subsystem's internal tables. Shared authentication, identifiers, and integration contracts remain configurable or explicitly **TBD** until approved; document dependencies without speculative implementation.

## Coding and Testing

Use UTF-8, final newlines, and spaces. Prefer `PascalCase` for React components/types, `camelCase` for TypeScript values, Python `snake_case` following PEP 8, and `kebab-case` directories. Follow configured formatters and linters.

Test every implemented behavior and bug fix. Include migrations for schema changes and update API documentation when contracts change. Run relevant validation before declaring completion.

## Security, Commits, and Reviews

Never commit secrets, credentials, real personal data, local environment files, generated dependencies, or unrelated subsystem code. Document configuration with safe values in `.env.example`.

Use short, imperative Conventional Commit subjects, for example `feat: ingest vehicle telemetry`. Pull requests must describe scope, linked issues, validation performed, migrations/configuration changes, API impact, and screenshots for UI work. Completion requires implemented behavior, passing relevant tests, updated migrations/contracts/docs/environment examples, and no out-of-scope artifacts.
