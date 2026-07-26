import { config } from "./config";
import { VehicleStatusCard } from "./features/vehicle-status/VehicleStatusCard";

export function App() {
  return (
    <main
      style={{
        fontFamily:
          'Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif',
        margin: "0 auto",
        maxWidth: "960px",
        padding: "48px 24px",
        color: "#172033",
      }}
    >
      <h1>Fleet and Transportation Management System</h1>
      <p>Simulated telemetry pilot</p>
      <VehicleStatusCard
        vehicleId={config.demoVehicleId}
        pollingIntervalMs={config.pollingIntervalMs}
      />
    </main>
  );
}
