from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

MANILA_LATITUDE = 14.5995
MANILA_LONGITUDE = 120.9842


def build_payload(
    vehicle_id: UUID,
    *,
    random_source: random.Random | None = None,
) -> dict[str, Any]:
    generator = random_source or random.Random()
    recorded_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return {
        "event_id": str(uuid4()),
        "vehicle_id": str(vehicle_id),
        "recorded_at": recorded_at,
        "latitude": round(
            MANILA_LATITUDE + generator.uniform(-0.005, 0.005),
            6,
        ),
        "longitude": round(
            MANILA_LONGITUDE + generator.uniform(-0.005, 0.005),
            6,
        ),
        "speed_kph": round(generator.uniform(0, 60), 2),
        "heading_degrees": round(generator.uniform(0, 359.99), 2),
    }
