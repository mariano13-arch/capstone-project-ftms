# Telemetry API v1

All timestamps are RFC 3339 with an explicit offset and are returned in UTC. Error responses use:

```json
{"error":{"code":"validation_error","message":"Request validation failed.","details":[]}}
```

## Submit telemetry

`POST /api/v1/telemetry` accepts `application/json` bodies up to 4096 bytes.

| Field | Type | Rules |
|---|---|---|
| `event_id` | UUID string | Required idempotency key |
| `vehicle_id` | UUID string | Required; known active vehicle |
| `recorded_at` | RFC 3339 string | Required; at most 30 days old or 5 minutes ahead |
| `latitude` | number | Required; `-90` through `90` |
| `longitude` | number | Required; `-180` through `180` |
| `speed_kph` | number | Required; `0` through `300` |
| `heading_degrees` | number | Required; `0` inclusive through `360` exclusive |

Unknown and extra fields are rejected.

```json
{
  "event_id": "018fd48c-6d7c-7a34-8d9b-f9c19ad07f31",
  "vehicle_id": "11111111-1111-4111-8111-111111111111",
  "recorded_at": "2026-07-27T09:15:30Z",
  "latitude": 14.5995,
  "longitude": 120.9842,
  "speed_kph": 37.5,
  "heading_degrees": 82.25
}
```

A new event returns `201 Created`:

```json
{
  "data": {
    "telemetry_id": 42,
    "event_id": "018fd48c-6d7c-7a34-8d9b-f9c19ad07f31",
    "vehicle_id": "11111111-1111-4111-8111-111111111111",
    "recorded_at": "2026-07-27T09:15:30Z",
    "received_at": "2026-07-27T09:15:31.184Z",
    "disposition": "accepted"
  }
}
```

### Idempotency

On `event_id` collision, the API compares normalized persisted `vehicle_id`, UTC `recorded_at`, coordinates, speed, and heading. Equivalent JSON key order, whitespace, numeric spelling, and timezone representations do not create a conflict.

- Equivalent retransmission: `200 OK`, original identifiers/timestamps, and `disposition: "duplicate"`.
- Different normalized telemetry: `409 Conflict` with code `event_id_conflict`.

The first accepted JSON object remains in `raw_payload`; duplicate requests never replace it.

Other responses are `404 vehicle_not_found`, `413 payload_too_large`, `415 unsupported_media_type`, and `422 validation_error`.

## Latest vehicle status

`GET /api/v1/vehicles/{vehicle_id}/status` accepts a UUID path parameter.

```json
{
  "data": {
    "vehicle_id": "11111111-1111-4111-8111-111111111111",
    "vehicle_code": "FTMS-DEMO-001",
    "display_name": "Demo Vehicle 1",
    "latest_telemetry": {
      "event_id": "018fd48c-6d7c-7a34-8d9b-f9c19ad07f31",
      "recorded_at": "2026-07-27T09:15:30Z",
      "received_at": "2026-07-27T09:15:31.184Z",
      "latitude": 14.5995,
      "longitude": 120.9842,
      "speed_kph": 37.5,
      "heading_degrees": 82.25
    },
    "is_stale": false,
    "stale_after_seconds": 60
  }
}
```

A known vehicle without telemetry returns `latest_telemetry: null` and `is_stale: null`. An unknown vehicle returns `404`.
