import { ApiError, fetchVehicleStatus } from "./vehicle-status";

const statusResponse = {
  data: {
    vehicle_id: "11111111-1111-4111-8111-111111111111",
    vehicle_code: "FTMS-DEMO-001",
    display_name: "Demo Vehicle 1",
    latest_telemetry: null,
    is_stale: null,
    stale_after_seconds: 60,
  },
};

afterEach(() => {
  vi.unstubAllGlobals();
});

it("requests the configured vehicle status endpoint", async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    json: vi.fn().mockResolvedValue(statusResponse),
  });
  vi.stubGlobal("fetch", fetchMock);

  const status = await fetchVehicleStatus(
    "11111111-1111-4111-8111-111111111111",
  );

  expect(status.vehicle_code).toBe("FTMS-DEMO-001");
  expect(fetchMock).toHaveBeenCalledWith(
    "/api/v1/vehicles/11111111-1111-4111-8111-111111111111/status",
    expect.objectContaining({ method: "GET" }),
  );
});

it("maps the stable API error envelope", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      json: vi.fn().mockResolvedValue({
        error: {
          code: "vehicle_not_found",
          message: "Vehicle was not found.",
        },
      }),
    }),
  );

  const request = fetchVehicleStatus(
    "22222222-2222-4222-8222-222222222222",
  );

  await expect(request).rejects.toEqual(
    new ApiError("Vehicle was not found.", 404, "vehicle_not_found"),
  );
});
