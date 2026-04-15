from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import httpx

from tafaqna_api.schemas import WahaParsedMessage


def _unwrap_message_container(payload: Mapping[str, Any]) -> dict[str, Any]:
    container: Any = payload.get("payload", payload)
    if isinstance(container, Mapping):
        messages = container.get("messages")
        if isinstance(messages, list) and messages:
            first = messages[0]
            if isinstance(first, Mapping):
                return dict(first)
        return dict(container)
    return {}


def _extract_text(message_payload: Mapping[str, Any]) -> str | None:
    message = message_payload.get("message")
    if not isinstance(message, Mapping):
        return None

    current: Mapping[str, Any] = message
    for nested_key in ("ephemeralMessage", "viewOnceMessageV2", "viewOnceMessage"):
        nested = current.get(nested_key)
        if isinstance(nested, Mapping) and isinstance(nested.get("message"), Mapping):
            current = nested["message"]

    candidates = [
        current.get("conversation"),
        current.get("extendedTextMessage", {}).get("text"),
        current.get("imageMessage", {}).get("caption"),
        current.get("videoMessage", {}).get("caption"),
        current.get("documentMessage", {}).get("caption"),
    ]

    for candidate in candidates:
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return None


def parse_waha_message(payload: Mapping[str, Any]) -> WahaParsedMessage:
    message_payload = _unwrap_message_container(payload)
    key = message_payload.get("key", {})

    if not isinstance(key, Mapping):
        key = {}

    return WahaParsedMessage(
        event=payload.get("event") if isinstance(payload.get("event"), str) else None,
        message_id=key.get("id") if isinstance(key.get("id"), str) else None,
        chat_id=key.get("remoteJid") if isinstance(key.get("remoteJid"), str) else None,
        sender=(
            key.get("participant")
            if isinstance(key.get("participant"), str)
            else message_payload.get("from")
        ),
        push_name=(
            message_payload.get("pushName")
            if isinstance(message_payload.get("pushName"), str)
            else None
        ),
        text=_extract_text(message_payload),
        from_me=bool(key.get("fromMe")),
        raw=dict(payload),
    )


class WahaClient:
    def __init__(
        self,
        *,
        base_url: str,
        default_session: str,
        api_key: str | None = None,
        timeout: float = 20.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.default_session = default_session
        self.api_key = api_key
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        return headers

    async def send_text(
        self,
        *,
        chat_id: str,
        text: str,
        session: str | None = None,
    ) -> dict[str, Any]:
        payload = {
            "chatId": chat_id,
            "text": text,
            "session": session or self.default_session,
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/sendText",
                json=payload,
                headers=self._headers(),
            )
            response.raise_for_status()
            return response.json()
