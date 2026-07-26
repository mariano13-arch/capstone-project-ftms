# ADR 0001: FTMS Modular Monolith

- Status: Accepted
- Date: 2026-07-27

## Decision

FTMS will use one monorepo, one React frontend, one FastAPI application, and one PostgreSQL/PostGIS database. Internal fleet and telemetry modules will have explicit service and logical-schema boundaries without network calls between them.

Milestone 1 will derive latest vehicle status from an indexed immutable-event query. It will not maintain a separate status projection.

The simulator is a development client. Edge firmware, analytics, optimization, reporting, authentication, WebSockets, and cross-subsystem APIs are deferred.

## Rationale

This structure provides the smallest verifiable end-to-end implementation while preserving clear ownership and a straightforward transaction model. It avoids premature distributed-system infrastructure and synchronization failure modes.

## Consequences

- Module boundaries must be enforced through code organization and reviews.
- Raw telemetry events remain append-only.
- Other Hotel and Restaurant Management System components may integrate only through future documented and versioned APIs.
- Shared authentication and identifier standards remain configurable or TBD until approved.
