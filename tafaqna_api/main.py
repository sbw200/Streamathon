from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request

from tafaqna_api.agents.tafaqna_agent import TafaqnaAgent
from tafaqna_api.config import Settings, get_settings
from tafaqna_api.schemas import (
    AgentRequest,
    AgentResponse,
    SendMessageRequest,
    WebhookResponse,
)
from tafaqna_api.services.waha import WahaClient, parse_waha_message


def build_agent(settings: Settings) -> TafaqnaAgent | None:
    if not settings.groq_api_key:
        return None
    return TafaqnaAgent(settings)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    app.state.waha_client = WahaClient(
        base_url=settings.waha_base_url,
        default_session=settings.waha_session,
        api_key=settings.waha_api_key,
    )
    app.state.agent = build_agent(settings)
    yield


app = FastAPI(title="tafaqna-api", lifespan=lifespan)


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_waha_client(request: Request) -> WahaClient:
    return request.app.state.waha_client


def get_agent(request: Request) -> TafaqnaAgent | None:
    return request.app.state.agent


@app.get("/health")
async def health(settings: Settings = Depends(get_app_settings)) -> dict[str, Any]:
    return {
        "status": "ok",
        "environment": settings.app_env,
        "groq_configured": bool(settings.groq_api_key),
    }


@app.post("/messages/send")
async def send_message(
    body: SendMessageRequest,
    waha_client: WahaClient = Depends(get_waha_client),
) -> dict[str, Any]:
    return await waha_client.send_text(
        chat_id=body.chat_id,
        text=body.text,
        session=body.session,
    )


@app.post("/agent/reply", response_model=AgentResponse)
async def agent_reply(
    body: AgentRequest,
    agent: TafaqnaAgent | None = Depends(get_agent),
    waha_client: WahaClient = Depends(get_waha_client),
) -> AgentResponse:
    if agent is None:
        raise HTTPException(
            status_code=400,
            detail="Groq is not configured. Set TAFAQNA_GROQ_API_KEY first.",
        )

    response = await agent.reply_to_customer_message(
        body.user_text,
        system_prompt=body.system_prompt,
    )

    if body.send_via_waha:
        if not body.chat_id:
            raise HTTPException(
                status_code=400,
                detail="chat_id is required when send_via_waha=true.",
            )
        await waha_client.send_text(chat_id=body.chat_id, text=response.reply)

    return response


@app.post("/webhooks/waha", response_model=WebhookResponse)
async def receive_waha_webhook(
    request: Request,
    settings: Settings = Depends(get_app_settings),
    agent: TafaqnaAgent | None = Depends(get_agent),
    waha_client: WahaClient = Depends(get_waha_client),
) -> WebhookResponse:
    payload = await request.json()
    parsed = parse_waha_message(payload)

    webhook_response = WebhookResponse(parsed=parsed)

    if (
        settings.auto_reply_with_agent
        and agent is not None
        and parsed.text
        and parsed.chat_id
        and not parsed.from_me
    ):
        agent_response = await agent.reply_to_customer_message(parsed.text)
        send_result = await waha_client.send_text(
            chat_id=parsed.chat_id,
            text=agent_response.reply,
        )
        webhook_response.agent_reply = agent_response.reply
        webhook_response.send_result = send_result

    return webhook_response
