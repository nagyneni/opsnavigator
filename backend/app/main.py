from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .data_loader import ensure_data_exists, load_incidents, load_logs, log_statistics
from .llm import generate_response
from .rag import OpsRag
from .schemas import StatsResponse, TroubleshootRequest, TroubleshootResponse


rag: OpsRag | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag
    ensure_data_exists()
    rag = OpsRag()
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

allow_origins = ["*"] if "*" in settings.cors_origins else [origin.strip() for origin in settings.cors_origins]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials="*" not in allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": settings.app_name}


@app.get("/api/stats", response_model=StatsResponse)
def stats() -> dict:
    return log_statistics(load_logs(), load_incidents())


@app.post("/api/troubleshoot", response_model=TroubleshootResponse)
def troubleshoot(request: TroubleshootRequest) -> dict:
    if rag is None:
        raise HTTPException(status_code=503, detail="RAG index is not ready")
    retrieved = rag.query(request)
    confidence = rag.confidence(retrieved)
    response = generate_response(retrieved, confidence)
    response["matched_logs"] = retrieved["logs"][:6]
    return response
