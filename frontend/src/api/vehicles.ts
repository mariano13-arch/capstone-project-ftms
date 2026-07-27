import { config } from "../config";

export type VehicleType = "sedan" | "suv" | "van" | "shuttle" | "truck" | "other";
export type ServiceStatus = "available" | "maintenance" | "out_of_service";

export interface Vehicle {
  id: string;
  vehicle_code: string;
  display_name: string;
  plate_number: string | null;
  vehicle_type: VehicleType | null;
  make: string | null;
  model: string | null;
  model_year: number | null;
  passenger_capacity: number | null;
  service_status: ServiceStatus;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export type VehicleInput = Omit<Vehicle, "id" | "is_active" | "created_at" | "updated_at">;

export class VehicleApiError extends Error {
  constructor(message: string, public status: number, public code: string) {
    super(message);
    this.name = "VehicleApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    ...init,
    credentials: "include",
    headers: { Accept: "application/json", ...(init?.body ? { "Content-Type": "application/json" } : {}), ...init?.headers },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new VehicleApiError(
      body.error?.message ?? "Vehicle request failed.",
      response.status,
      body.error?.code ?? "request_failed",
    );
  }
  return body as T;
}

export async function listVehicles(
  params: URLSearchParams,
  signal?: AbortSignal,
): Promise<{data: Vehicle[]; meta: {total: number; limit: number; offset: number}}> {
  return request(`/vehicles?${params.toString()}`, { signal });
}

export async function createVehicle(input: VehicleInput): Promise<Vehicle> {
  const result = await request<{data: Vehicle}>("/vehicles", { method: "POST", body: JSON.stringify(input) });
  return result.data;
}

export async function updateVehicle(id: string, input: Partial<VehicleInput>): Promise<Vehicle> {
  const result = await request<{data: Vehicle}>(`/vehicles/${id}`, { method: "PATCH", body: JSON.stringify(input) });
  return result.data;
}

export async function setVehicleActive(id: string, isActive: boolean): Promise<Vehicle> {
  const result = await request<{data: Vehicle}>(`/vehicles/${id}/activation`, { method: "PATCH", body: JSON.stringify({ is_active: isActive }) });
  return result.data;
}
