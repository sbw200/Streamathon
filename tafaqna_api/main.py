from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from tafaqna_api.agents.tafaqna_agent import TafaqnaAgent
from tafaqna_api.config import Settings, get_settings
from tafaqna_api.schemas import (
    AnalysisResponse,
    BillingDecision,
    DecisionRequest,
    ExtractedAgreement,
    ExtractRequest,
    GenerateRequest,
    GenerateResponse,
)
from tafaqna_api.services.decision import decide_billing_flow
from tafaqna_api.services.stream import StreamService, StreamServiceError

STATIC_DIR = Path(__file__).resolve().parent / "static"


def build_agent(settings: Settings) -> TafaqnaAgent | None:
    if not settings.groq_api_key:
        return None
    return TafaqnaAgent(settings)


def build_stream_service(settings: Settings) -> StreamService:
    return StreamService(settings)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    app.state.agent = build_agent(settings)
    app.state.stream_service = build_stream_service(settings)
    yield


app = FastAPI(title="tafaqna-api", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_agent(request: Request) -> TafaqnaAgent | None:
    return request.app.state.agent


def get_stream_service(request: Request) -> StreamService:
    return request.app.state.stream_service


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health(settings: Settings = Depends(get_app_settings)) -> dict[str, Any]:
    return {
        "status": "ok",
        "environment": settings.app_env,
        "groq_configured": bool(settings.groq_api_key),
        "stream_configured": settings.stream_configured,
    }


@app.post("/extract", response_model=ExtractedAgreement)
async def extract_agreement(
    body: ExtractRequest,
    agent: TafaqnaAgent | None = Depends(get_agent),
) -> ExtractedAgreement:
    if agent is None:
        raise HTTPException(
            status_code=400,
            detail="Groq is not configured. Set TAFAQNA_GROQ_API_KEY first.",
        )
    try:
        return await agent.extract_agreement(
            body.agreement_text,
            system_prompt=body.system_prompt,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/generate", response_model=GenerateResponse)
async def generate_links(
    body: GenerateRequest,
    stream_service: StreamService = Depends(get_stream_service),
) -> GenerateResponse:
    try:
        return await stream_service.generate(
            body.extracted,
            body.decision,
            dry_run=body.dry_run,
        )
    except StreamServiceError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={
                "message": exc.message,
                "preview_actions": [action.model_dump() for action in exc.preview_actions],
            },
        ) from exc


@app.post("/decide", response_model=BillingDecision)
async def decide_flow(body: DecisionRequest) -> BillingDecision:
    return decide_billing_flow(body.extracted)


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_agreement(
    body: ExtractRequest,
    agent: TafaqnaAgent | None = Depends(get_agent),
) -> AnalysisResponse:
    if agent is None:
        raise HTTPException(
            status_code=400,
            detail="Groq is not configured. Set TAFAQNA_GROQ_API_KEY first.",
        )
    try:
        return await agent.analyze_agreement(
            body.agreement_text,
            system_prompt=body.system_prompt,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
