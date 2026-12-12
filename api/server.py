import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router as api_router
from api.websocket import ws_router

# Config
PROJECT_NAME = "BFB AI Trading Bot"
VERSION = "0.1.0"

# Allow origins for mobile app & local dev
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app = FastAPI(
    title=PROJECT_NAME,
    version=VERSION,
    docs_url="/docs" if os.getenv("ENABLE_DOCS", "true").lower() != "false" else None,
    redoc_url="/redoc" if os.getenv("ENABLE_DOCS", "true").lower() != "false" else None,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/", summary="Root", include_in_schema=False)
def root():
    return {"message": f"{PROJECT_NAME} v{VERSION} läuft", "docs": "/docs" if app.docs_url else "disabled"}


# Include main API router (all routes under /api)
app.include_router(api_router, prefix="/api", tags=["API"])

# Include WebSocket router (canlı axın: /ws/live)
app.include_router(ws_router, tags=["WebSocket"])


# Health check
@app.get("/health", summary="Health check", include_in_schema=False)
def health():
    return {"status": "ok"}
