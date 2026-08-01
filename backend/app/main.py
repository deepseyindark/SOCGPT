from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import auth, dashboard, logs, alerts, mitre, threat_intel

# Phase 1: create tables directly from models.
# Phase 2+ switches to Alembic migrations so schema changes are versioned.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SOCGPT API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(logs.router)
app.include_router(alerts.router)
app.include_router(mitre.router)
app.include_router(threat_intel.router)


@app.get("/health")
def health():
    return {"status": "ok"}
