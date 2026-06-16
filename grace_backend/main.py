# main.py
import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from database import engine
import models
# ◄ Imported our new modular feature routers
from routers import workspace, router_pipeline, tasks, logs

# Synchronously spin up relational table structures on engine boot
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="G.R.A.C.E. Core System",
    version="1.0.0",
    description="Genuinely Reliable Assistant for Command & Execution Local System Engine"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount our unified application endpoints
app.include_router(workspace.router)
app.include_router(router_pipeline.router)
app.include_router(tasks.router)   # ◄ Mounted
app.include_router(logs.router)    # ◄ Mounted

@app.get("/api/health")
async def health_check():
    return {
        "status": "operational",
        "engine": "GRACE_CORE_v1.0.0",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "subsystems": {
            "sqlite_persistence": "connected",
            "routing_pipeline": "active",
            "sse_multiplexer": "active"
        }
    }