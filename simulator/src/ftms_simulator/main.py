from __future__ import annotations

import argparse
import os
import time
from uuid import UUID

import httpx

from ftms_simulator.payloads import build_payload

DEFAULT_VEHICLE_ID = "11111111-1111-4111-8111-111111111111"


def submit_payload(
    client: httpx.Client,
    api_base_url: str,
    payload: dict,
) -> dict:
    response = client.post(
        f"{api_base_url.rstrip('/')}/telemetry",
        json=payload,
        headers={"content-type": "application/json"},
    )
    response.raise_for_status()
    return response.json()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Submit simulated FTMS telemetry.")
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="Number of events to submit.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.count < 1:
        raise SystemExit("--count must be at least 1")

    api_base_url = os.getenv(
        "FTMS_API_BASE_URL",
        "http://localhost:8000/api/v1",
    )
    vehicle_id = UUID(
        os.getenv("FTMS_DEMO_VEHICLE_ID", DEFAULT_VEHICLE_ID)
    )
    interval = float(os.getenv("FTMS_SIMULATOR_INTERVAL_SECONDS", "5"))

    with httpx.Client(timeout=10) as client:
        for index in range(args.count):
            result = submit_payload(
                client,
                api_base_url,
                build_payload(vehicle_id),
            )
            data = result["data"]
            print(
                f"event={data['event_id']} disposition={data['disposition']}",
                flush=True,
            )
            if index + 1 < args.count:
                time.sleep(interval)


if __name__ == "__main__":
    main()
