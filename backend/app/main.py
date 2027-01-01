from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.v1 import auth, dashboard_reports_system, integrations_backup, payment_provider, pos_workflows, resources
from app.core.config import settings
from app.core.database import AsyncSessionLocal


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/health/live")
async def health_live():
    return {"status": "ok", "service": "epms-bmc-backend"}


@app.get("/health/ready")
async def health_ready():
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        return JSONResponse(status_code=503, content={"status": "unready", "detail": str(exc)[:120]})


# Order matters: specific routers before generic /{resource} router
app.include_router(auth.router, prefix="/api/v1")
app.include_router(payment_provider.router, prefix="/api/v1")
app.include_router(integrations_backup.router, prefix="/api/v1")
app.include_router(pos_workflows.router, prefix="/api/v1")
app.include_router(dashboard_reports_system.router, prefix="/api/v1")
app.include_router(resources.router, prefix="/api/v1")
