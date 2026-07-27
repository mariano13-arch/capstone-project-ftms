# Vehicle Management API v1

All endpoints require the FTMS session cookie. Authenticated users may read
vehicles; create, update, and activation changes require `super_admin`.

## Endpoints

- `GET /api/v1/vehicles` lists records. Filters: `search`, `vehicle_type`,
  `service_status`, `is_active`, `limit` (1–100), and `offset`.
- `GET /api/v1/vehicles/{vehicle_id}` returns one record.
- `POST /api/v1/vehicles` creates a vehicle.
- `PATCH /api/v1/vehicles/{vehicle_id}` applies supplied fields only. Explicit
  `null` clears nullable descriptive fields.
- `PATCH /api/v1/vehicles/{vehicle_id}/activation` accepts `is_active`.

Search matches code, plate, or display name case-insensitively. Results order by
active state descending, code ascending, then UUID. Lists include pagination
`meta`; all responses use a `data` envelope.

Codes and plates are trimmed and uppercased. New records require code, display
name, plate, and type. Service states are `available`, `maintenance`, and
`out_of_service`.

Errors use the shared error envelope. Duplicate code or plate returns
`409 vehicle_conflict`, missing records return `404 vehicle_not_found`, and an
unauthorized mutation returns `403 insufficient_role`.

Deactivation preserves telemetry history and causes the existing active-vehicle
ingestion check to reject new events until reactivation.
