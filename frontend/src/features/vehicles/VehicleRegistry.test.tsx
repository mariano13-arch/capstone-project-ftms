import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { AuthContext, type AuthContextValue } from "../../auth/AuthContext";
import * as api from "../../api/vehicles";
import { VehicleRegistry } from "./VehicleRegistry";

vi.mock("../../api/vehicles", async (original) => ({ ...(await original<typeof import("../../api/vehicles")>()), listVehicles: vi.fn(), createVehicle: vi.fn(), updateVehicle: vi.fn(), setVehicleActive: vi.fn() }));

const vehicle: api.Vehicle = {
  id: "11111111-1111-4111-8111-111111111111", vehicle_code: "FTMS-001",
  display_name: "Hotel Shuttle", plate_number: "ABC-123", vehicle_type: "shuttle",
  make: "Toyota", model: "HiAce", model_year: 2024, passenger_capacity: 12,
  service_status: "available", is_active: true, created_at: "2026-01-01T00:00:00Z", updated_at: "2026-01-01T00:00:00Z",
};
const auth: AuthContextValue = { status: "authenticated", user: { id: "1", email: "admin@example.com", display_name: "Admin", role: "super_admin" }, login: vi.fn(), logout: vi.fn() };

describe("VehicleRegistry", () => {
  beforeEach(() => {
    vi.mocked(api.listVehicles).mockReset().mockResolvedValue({ data: [vehicle], meta: { total: 1, limit: 100, offset: 0 } });
    vi.mocked(api.createVehicle).mockReset();
    vi.mocked(api.updateVehicle).mockReset();
    vi.mocked(api.setVehicleActive).mockReset();
  });

  it("renders records, filters, and management actions", async () => {
    render(<AuthContext.Provider value={auth}><VehicleRegistry /></AuthContext.Provider>);
    expect(await screen.findByText("FTMS-001")).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Search"), { target: { value: "shuttle" } });
    await waitFor(() => {
      const params = vi.mocked(api.listVehicles).mock.calls.at(-1)?.[0];
      expect(params?.get("search")).toBe("shuttle");
    });
    fireEvent.click(screen.getByRole("button", { name: "View" }));
    expect(screen.getByRole("dialog", { name: "Hotel Shuttle" })).toBeInTheDocument();
  });

  it("opens the accessible add form", async () => {
    render(<AuthContext.Provider value={auth}><VehicleRegistry /></AuthContext.Provider>);
    await screen.findByText("FTMS-001");
    fireEvent.click(screen.getByRole("button", { name: "Add vehicle" }));
    expect(screen.getByRole("dialog", { name: "Add vehicle" })).toBeInTheDocument();
    expect(screen.getByLabelText("Plate number")).toBeRequired();

    fireEvent.keyDown(document, { key: "Tab", shiftKey: true });
    expect(screen.getByRole("button", { name: "Save vehicle" })).toHaveFocus();
  });

  it("keeps mutation errors visible in the dialog and locks duplicate submits", async () => {
    let rejectCreate: (reason: Error) => void = () => undefined;
    vi.mocked(api.createVehicle).mockReturnValue(
      new Promise((_, reject) => { rejectCreate = reject; }),
    );
    render(<AuthContext.Provider value={auth}><VehicleRegistry /></AuthContext.Provider>);
    await screen.findByText("FTMS-001");
    fireEvent.click(screen.getByRole("button", { name: "Add vehicle" }));
    fireEvent.change(screen.getByLabelText("Vehicle code"), { target: { value: "FTMS-002" } });
    fireEvent.change(screen.getByLabelText("Display name"), { target: { value: "Second Van" } });
    fireEvent.change(screen.getByLabelText("Plate number"), { target: { value: "XYZ-789" } });
    const save = screen.getByRole("button", { name: "Save vehicle" });
    fireEvent.click(save);
    fireEvent.submit(save.closest("form")!);
    expect(api.createVehicle).toHaveBeenCalledOnce();

    rejectCreate(new api.VehicleApiError("Plate already exists.", 409, "vehicle_conflict"));
    expect(await screen.findByRole("alert")).toHaveTextContent("Plate already exists.");
    expect(screen.getByRole("dialog", { name: "Add vehicle" })).toBeInTheDocument();
  });

  it("aborts an obsolete list request when filters change", async () => {
    let firstSignal: AbortSignal | undefined;
    vi.mocked(api.listVehicles)
      .mockImplementationOnce((_params, signal) => {
        firstSignal = signal;
        return new Promise(() => undefined);
      })
      .mockResolvedValue({ data: [], meta: { total: 0, limit: 100, offset: 0 } });
    render(<AuthContext.Provider value={auth}><VehicleRegistry /></AuthContext.Provider>);
    await waitFor(() => expect(api.listVehicles).toHaveBeenCalledOnce());
    fireEvent.change(screen.getByLabelText("Search"), { target: { value: "new" } });
    await waitFor(() => expect(api.listVehicles).toHaveBeenCalledTimes(2));
    expect(firstSignal?.aborted).toBe(true);
  });

  it("loads the next page without hiding the total", async () => {
    vi.mocked(api.listVehicles).mockResolvedValue({
      data: [vehicle],
      meta: { total: 30, limit: 25, offset: 0 },
    });
    render(<AuthContext.Provider value={auth}><VehicleRegistry /></AuthContext.Provider>);
    await screen.findByText("FTMS-001");
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    await waitFor(() => {
      const params = vi.mocked(api.listVehicles).mock.calls.at(-1)?.[0];
      expect(params?.get("offset")).toBe("25");
    });
  });
});
