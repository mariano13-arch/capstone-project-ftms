import { config } from "../config";

export interface LatestTelemetry {
  event_id: string;
  recorded_at: string;
  received_at: string;
  latitude: number;
  longitude: number;
  speed_kph: number;
  heading_degrees: number;
}

export interface VehicleStatus {
  vehicle_id: string;
  vehicle_code: string;
  display_name: string;
  latest_telemetry: LatestTelemetry | null;
  is_stale: boolean | null;
  stale_after_seconds: number;
}

interface VehicleStatusEnvelope {
  data: VehicleStatus;
}

interface ErrorEnvelope {
  error?: {
    code?: string;
    message?: string;
  };
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly code: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export async function fetchVehicleStatus(
  vehicleId: string,
  signal?: AbortSignal,
): Promise<VehicleStatus> {
  const response = await fetch(
    `${config.apiBaseUrl}/vehicles/${encodeURIComponent(vehicleId)}/status`,
    {
      method: "GET",
      headers: { Accept: "application/json" },
      signal,
    },
  );

  if (!response.ok) {
    let error: ErrorEnvelope = {};
    try {
      error = (await response.json()) as ErrorEnvelope;
    } catch {
      // The stable fallback avoids exposing an upstream response body.
    }
    throw new ApiError(
      error.error?.message ?? "Vehicle status could not be loaded.",
      response.status,
      error.error?.code ?? "request_failed",
    );
  }

  const body = (await response.json()) as VehicleStatusEnvelope;
  return body.data;
}
