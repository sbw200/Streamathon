from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from tafaqna_api.schemas import AnalysisResponse, ConversationRequest, PaymentRequest, PaymentResponse
from tafaqna_api.services.demo import analyze_conversation, simulate_stream_payment

STATIC_DIR = Path(__file__).resolve().parent / "static"
FAVICON_PATH = STATIC_DIR / "favicon.svg"

app = FastAPI(title="Creator Deal Rooms")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def root() -> RedirectResponse:
    return RedirectResponse(url="/demo", status_code=307)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    return FileResponse(FAVICON_PATH, media_type="image/svg+xml")


@app.get("/demo")
async def demo() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/demo/analyze", response_model=AnalysisResponse)
async def analyze(body: ConversationRequest) -> AnalysisResponse:
    return analyze_conversation(body.conversation)


@app.post("/api/demo/pay", response_model=PaymentResponse)
async def pay(body: PaymentRequest) -> PaymentResponse:
    return simulate_stream_payment(body.room)
