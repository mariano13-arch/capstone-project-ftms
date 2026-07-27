from fastapi import APIRouter

from ftms.api.health import router as health_router
from ftms.modules.auth.router import router as auth_router
from ftms.modules.fleet.router import router as fleet_router
from ftms.modules.telemetry.router import router as telemetry_router

router = APIRouter()
router.include_router(health_router)
router.include_router(auth_router)
router.include_router(fleet_router)
router.include_router(telemetry_router)
