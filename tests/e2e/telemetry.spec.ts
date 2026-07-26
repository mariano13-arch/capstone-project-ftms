import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";

const apiBaseUrl =
  process.env.FTMS_API_BASE_URL ?? "http://localhost:8000/api/v1";
const vehicleId =
  process.env.FTMS_DEMO_VEHICLE_ID ??
  "11111111-1111-4111-8111-111111111111";

test("simulated telemetry reaches the vehicle-status card", async ({
  page,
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

  await page.goto("/");

  await expect(page.getByText("FTMS-DEMO-001")).toBeVisible();
  await expect(page.getByText("37.50 km/h")).toBeVisible();
  await expect(page.getByText("14.599500, 120.984200")).toBeVisible();
  await expect(page.getByText(eventId)).toBeVisible();
});
