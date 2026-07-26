import { render, screen } from "@testing-library/react";

import { App } from "./App";
import { fetchVehicleStatus } from "./api/vehicle-status";

vi.mock("./api/vehicle-status", () => ({
  fetchVehicleStatus: vi.fn(),
}));

describe("App", () => {
  beforeEach(() => {
    vi.mocked(fetchVehicleStatus).mockResolvedValue({
      vehicle_id: "11111111-1111-4111-8111-111111111111",
      vehicle_code: "FTMS-DEMO-001",
      display_name: "Demo Vehicle 1",
      latest_telemetry: null,
      is_stale: null,
      stale_after_seconds: 60,
    });
  });

  it("identifies the FTMS development environment", async () => {
    render(<App />);

    expect(
      screen.getByRole("heading", {
        name: "Fleet and Transportation Management System",
      }),
    ).toBeInTheDocument();
    expect(
      await screen.findByText(
        "No telemetry has been received for this vehicle.",
      ),
    ).toBeInTheDocument();
  });
});
