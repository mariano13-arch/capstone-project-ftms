import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";

const apiBaseUrl =
  process.env.FTMS_API_BASE_URL ?? "http://localhost:8000/api/v1";
const vehicleId =
  process.env.FTMS_DEMO_VEHICLE_ID ??
  "11111111-1111-4111-8111-111111111111";

test("simulated telemetry remains available through the status API", async ({
  request,
}) => {
  const eventId = randomUUID();
  const telemetry = {
    event_id: eventId,
    vehicle_id: vehicleId,
    recorded_at: new Date().toISOString(),
    latitude: 14.5995,
    longitude: 120.9842,
    speed_kph: 37.5,
    heading_degrees: 82.25,
  };

  const ingestion = await request.post(`${apiBaseUrl}/telemetry`, {
    data: telemetry,
    headers: { "content-type": "application/json" },
  });
  expect(ingestion.status()).toBe(201);

  const status = await request.get(
    `${apiBaseUrl}/vehicles/${vehicleId}/status`,
  );
  expect(status.status()).toBe(200);
  const body = (await status.json()) as {
    data: { latest_telemetry: { event_id: string } };
  };
  expect(body.data.latest_telemetry.event_id).toBe(eventId);
});
