import { useEffect, useState } from "react";

import {
  fetchVehicleStatus,
  type VehicleStatus,
} from "../../api/vehicle-status";

interface VehicleStatusCardProps {
  vehicleId: string;
  pollingIntervalMs?: number;
}

export function VehicleStatusCard({
  vehicleId,
  pollingIntervalMs = 10_000,
}: VehicleStatusCardProps) {
  const [status, setStatus] = useState<VehicleStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    let activeController: AbortController | null = null;

    const load = async () => {
      activeController?.abort();
      activeController = new AbortController();
      try {
        const nextStatus = await fetchVehicleStatus(
          vehicleId,
          activeController.signal,
        );
        if (mounted) {
          setStatus(nextStatus);
          setError(null);
        }
      } catch (requestError) {
        if (
          mounted &&
          !(requestError instanceof DOMException && requestError.name === "AbortError")
        ) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Vehicle status could not be loaded.",
          );
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    };

    void load();
    const pollingTimer = window.setInterval(() => {
      void load();
    }, pollingIntervalMs);

    return () => {
      mounted = false;
      activeController?.abort();
      window.clearInterval(pollingTimer);
    };
  }, [pollingIntervalMs, vehicleId]);

  return (
    <section
      aria-labelledby="vehicle-status-heading"
      style={{
        border: "1px solid #d8dee9",
        borderRadius: "12px",
        maxWidth: "720px",
        padding: "24px",
        boxShadow: "0 10px 30px rgba(31, 41, 55, 0.08)",
      }}
    >
      <h2 id="vehicle-status-heading">Latest vehicle status</h2>

      {loading && !status ? <p role="status">Loading vehicle status…</p> : null}
      {error ? <p role="alert">{error}</p> : null}

      {status ? (
        <>
          <header>
            <strong>{status.vehicle_code}</strong>
            <span> — {status.display_name}</span>
          </header>

          {!status.latest_telemetry ? (
            <p>No telemetry has been received for this vehicle.</p>
          ) : (
            <dl
              style={{
                display: "grid",
                gridTemplateColumns: "max-content 1fr",
                gap: "8px 16px",
                marginBottom: 0,
              }}
            >
              <dt>Freshness</dt>
              <dd>
                {status.is_stale ? (
                  <strong style={{ color: "#9a3412" }}>Stale</strong>
                ) : (
                  <strong style={{ color: "#166534" }}>Current</strong>
                )}
              </dd>
              <dt>Recorded</dt>
              <dd>
                <time dateTime={status.latest_telemetry.recorded_at}>
                  {new Date(
                    status.latest_telemetry.recorded_at,
                  ).toLocaleString()}
                </time>
              </dd>
              <dt>Speed</dt>
              <dd>{status.latest_telemetry.speed_kph.toFixed(2)} km/h</dd>
              <dt>Heading</dt>
              <dd>
                {status.latest_telemetry.heading_degrees.toFixed(2)}°
              </dd>
              <dt>Coordinates</dt>
              <dd>
                {status.latest_telemetry.latitude.toFixed(6)},{" "}
                {status.latest_telemetry.longitude.toFixed(6)}
              </dd>
              <dt>Event</dt>
              <dd>
                <code>{status.latest_telemetry.event_id}</code>
              </dd>
            </dl>
          )}
        </>
      ) : null}
    </section>
  );
}
