import { createVehicle, listVehicles, setVehicleActive, updateVehicle, VehicleApiError } from "./vehicles";

const fetchMock = vi.fn();
vi.stubGlobal("fetch", fetchMock);

describe("vehicle API", () => {
  beforeEach(() => fetchMock.mockReset());

  it("lists vehicles with session credentials", async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ data: [], meta: { total: 0, limit: 25, offset: 0 } }), { status: 200 }));
    await listVehicles(new URLSearchParams({ search: "FTMS" }));
    expect(fetchMock).toHaveBeenCalledWith("/api/v1/vehicles?search=FTMS", expect.objectContaining({ credentials: "include" }));
  });

  it("sends create, update, and activation requests", async () => {
    const vehicle = { id: "1" };
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ data: vehicle }), { status: 200 }));
    const input = { vehicle_code: "FTMS-001", display_name: "Hotel Van", plate_number: "ABC-123", vehicle_type: "van" as const, make: null, model: null, model_year: null, passenger_capacity: 8, service_status: "available" as const };
    await createVehicle(input);
    await updateVehicle("1", { display_name: "Updated" });
    await setVehicleActive("1", false);
    expect(fetchMock.mock.calls.map(call => call[1]?.method)).toEqual(["POST", "PATCH", "PATCH"]);
  });

  it("maps stable API errors", async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ error: { code: "vehicle_conflict", message: "Already exists." } }), { status: 409 }));
    await expect(createVehicle({} as never)).rejects.toEqual(expect.objectContaining<Partial<VehicleApiError>>({ status: 409, code: "vehicle_conflict" }));
  });
});
