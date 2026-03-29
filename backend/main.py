import json
import time
from collections import defaultdict
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sse_starlette.sse import EventSourceResponse

from backend.models import AnalysisRequest
from backend.services.agent_runner import run_analysis

app = FastAPI(title="Agentic Love Calculator")

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

# Simple in-memory rate limiter: max 3 analyses per IP per 10 minutes
_rate_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT = 3
RATE_WINDOW = 600  # seconds


def _check_rate_limit(ip: str):
    now = time.time()
    _rate_store[ip] = [t for t in _rate_store[ip] if now - t < RATE_WINDOW]
    if len(_rate_store[ip]) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a few minutes before trying again.")
    _rate_store[ip].append(now)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze(request: Request, body: AnalysisRequest):
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip)
    async def event_generator():
        try:
            async for event in run_analysis(body.boy, body.girl):
                if await request.is_disconnected():
                    break
                yield {
                    "event": event["event"],
                    "data": json.dumps(event["data"])
                }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"message": str(e)})
            }

    return EventSourceResponse(event_generator())


# Serve frontend static files
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.head("/")
@app.get("/")
async def serve_index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))
