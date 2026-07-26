import { render, screen, waitFor } from "@testing-library/react";

import { fetchVehicleStatus } from "../../api/vehicle-status";
import { VehicleStatusCard } from "./VehicleStatusCard";

vi.mock("../../api/vehicle-status", () => ({
  fetchVehicleStatus: vi.fn(),
}));

const fetchStatusMock = vi.mocked(fetchVehicleStatus);

const currentStatus = {
  vehicle_id: "11111111-1111-4111-8111-111111111111",
  vehicle_code: "FTMS-DEMO-001",
  display_name: "Demo Vehicle 1",
  latest_telemetry: {
    event_id: "018fd48c-6d7c-7a34-8d9b-f9c19ad07f31",
    recorded_at: "2026-07-27T09:15:30Z",
    received_at: "2026-07-27T09:15:31Z",
    latitude: 14.5995,
    longitude: 120.9842,
    speed_kph: 37.5,
    heading_degrees: 82.25,
  },
  is_stale: false,
  stale_after_seconds: 60,
};

beforeEach(() => {
  fetchStatusMock.mockReset();
});

it("displays the latest stored telemetry", async () => {
  fetchStatusMock.mockResolvedValue(currentStatus);

  render(
    <VehicleStatusCard
      vehicleId="11111111-1111-4111-8111-111111111111"
    />,
  );

  expect(screen.getByRole("status")).toHaveTextContent("Loading");
  await waitFor(() => {
    expect(screen.getByText("FTMS-DEMO-001")).toBeInTheDocument();
  });
  expect(screen.getByText("37.50 km/h")).toBeInTheDocument();
  expect(
    screen.getByText("14.599500, 120.984200"),
  ).toBeInTheDocument();
  expect(screen.getByText("Current")).toBeInTheDocument();
});

it("displays the no-telemetry state", async () => {
  fetchStatusMock.mockResolvedValue({
    ...currentStatus,
    latest_telemetry: null,
    is_stale: null,
  });

  render(
    <VehicleStatusCard
      vehicleId="11111111-1111-4111-8111-111111111111"
    />,
  );

  expect(
    await screen.findByText(
      "No telemetry has been received for this vehicle.",
    ),
  ).toBeInTheDocument();
});

it("keeps a visible error state when loading fails", async () => {
  fetchStatusMock.mockRejectedValue(new Error("Vehicle was not found."));

  render(
    <VehicleStatusCard
      vehicleId="22222222-2222-4222-8222-222222222222"
    />,
  );

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Vehicle was not found.",
  );
});
