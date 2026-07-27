# FTMS Architecture

## Scope

FTMS is one bounded subsystem within the wider Hotel and Restaurant Management System. Other groups' systems remain outside this repository. Future integration must use documented, versioned APIs; FTMS must never depend on another subsystem's internal tables.

Milestone 1 is a local-development prototype that uses only a seeded demo vehicle and simulated telemetry. It makes no claim that the client currently operates an in-house fleet.

## Modular monolith

The central platform consists of one React frontend, one FastAPI application, and one PostgreSQL 17/PostGIS database. The FastAPI application contains internal `auth`, `fleet`, and `telemetry` modules that share a process and transaction boundary while exposing behavior through module services rather than cross-module repository access.

Logical PostgreSQL schemas mirror these boundaries:

- `auth` owns local users and database-backed sessions.
- `fleet` owns vehicle identity and status metadata.
- `telemetry` owns immutable telemetry events.

The telemetry simulator is an external development client, not a microservice. It communicates only through `POST /api/v1/telemetry`.

## Data flow

1. An idempotent seed job creates one internal demo vehicle.
2. The simulator sends a device-recorded event UUID and telemetry values.
3. FastAPI validates the request and vehicle.
4. PostgreSQL stores normalized values, a WGS84 PostGIS point, and the accepted JSON object.
5. A latest-status query orders by device-recorded time, then server-received time and row identity.
6. React polls the status endpoint and renders a functional card.

Raw accepted events are append-only. `raw_payload` is JSONB for audit and debugging; JSONB does not preserve the original HTTP body byte-for-byte. Real-time ingestion remains separate from future batch ETL.

## Authentication boundary

The first authentication slice supports one seeded local `super_admin`. Passwords
are Argon2 hashes, and opaque browser tokens are stored only as SHA-256 hashes in
`auth.sessions`. The browser receives the token in an HttpOnly, SameSite cookie;
the Secure flag is configurable for local HTTP and required for HTTPS.

This slice protects the minimal React authenticated route. Telemetry endpoints
remain unchanged and local-development-only. The database is not exposed to the
host. FastAPI uses a restricted runtime role, while migrations and seeding use
the owner role. Physical-device trust, shared identity, and cross-subsystem
authentication remain TBD.

The fleet module owns the vehicle registry and reversible lifecycle state.
Authenticated reads and Super Admin mutations stay within the modular monolith.
Deactivation preserves prior telemetry while the existing active-vehicle check
blocks new ingestion until reactivation.

## Deferred capabilities

WebSockets, firmware, physical sensors, TensorFlow Lite Micro, XGBoost, OR-Tools,
ETL/reporting, role management, password reset, email verification, social
login, 2FA, maps, production deployment, and cross-subsystem APIs are deferred.
