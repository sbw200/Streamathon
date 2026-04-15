from typing import Any

from pydantic import BaseModel, Field


class SendMessageRequest(BaseModel):
    chat_id: str
    text: str
    session: str | None = None


class WahaParsedMessage(BaseModel):
    event: str | None = None
    message_id: str | None = None
    chat_id: str | None = None
    sender: str | None = None
    push_name: str | None = None
    text: str | None = None
    from_me: bool = False
    raw: dict[str, Any] = Field(default_factory=dict)


class AgentRequest(BaseModel):
    user_text: str
    chat_id: str | None = None
    system_prompt: str | None = None
    send_via_waha: bool = False


class AgentToolResult(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    result: Any = None


class AgentResponse(BaseModel):
    reply: str
    tool_results: list[AgentToolResult] = Field(default_factory=list)


class WebhookResponse(BaseModel):
    parsed: WahaParsedMessage
    agent_reply: str | None = None
    send_result: dict[str, Any] | None = None
