from fastapi import APIRouter

from ftms.api.health import router as health_router
from ftms.modules.telemetry.router import router as telemetry_router

router = APIRouter()
router.include_router(health_router)
router.include_router(telemetry_router)
