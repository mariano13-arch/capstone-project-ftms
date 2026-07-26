const defaultVehicleId = "11111111-1111-4111-8111-111111111111";

export const config = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "/api/v1",
  demoVehicleId:
    import.meta.env.VITE_DEMO_VEHICLE_ID ?? defaultVehicleId,
  pollingIntervalMs: 10_000,
} as const;
