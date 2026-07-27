from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ftms.api.router import router
from ftms.core.config import get_settings
from ftms.core.errors import DomainError, error_body

settings = get_settings()

app = FastAPI(
    title="Fleet and Transportation Management System",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_cors_origins,
    allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def protect_telemetry_ingestion(request: Request, call_next):
    if request.method == "POST" and request.url.path == "/api/v1/telemetry":
        media_type = request.headers.get("content-type", "").split(";", 1)[0].lower()
        if media_type != "application/json":
            return JSONResponse(
                status_code=415,
                content=error_body(
                    "unsupported_media_type",
                    "Content-Type must be application/json.",
                ),
            )
        body = await request.body()
        if len(body) > settings.max_telemetry_bytes:
            return JSONResponse(
                status_code=413,
                content=error_body(
                    "payload_too_large",
                    (
                        "Telemetry payload exceeds "
                        f"{settings.max_telemetry_bytes} bytes."
                    ),
                ),
            )
    return await call_next(request)


@app.exception_handler(DomainError)
async def handle_domain_error(
    _request: Request,
    exception: DomainError,
) -> JSONResponse:
    return JSONResponse(
        status_code=exception.status_code,
        content=error_body(
            exception.code,
            exception.message,
            exception.details,
        ),
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    _request: Request,
    exception: RequestValidationError,
) -> JSONResponse:
    details = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
        }
        for error in exception.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=error_body(
            "validation_error",
            "Request validation failed.",
            details,
        ),
    )


app.include_router(router)
