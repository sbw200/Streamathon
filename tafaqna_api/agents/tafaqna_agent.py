from __future__ import annotations

from typing import Any

from tafaqna_api.config import Settings
from tafaqna_api.services.groq_agent import GroqAgent


class TafaqnaAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.agent = GroqAgent(
            api_key=settings.groq_api_key or "",
            model=settings.groq_model,
            base_url=settings.groq_base_url,
            temperature=settings.groq_temperature,
            system_prompt=settings.system_prompt,
        )

    def register_tool(
        self,
        *,
        name: str,
        description: str,
        parameters: dict[str, Any],
        handler: Any,
    ) -> None:
        self.agent.register_tool(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler,
        )

    async def reply_to_customer_message(
        self,
        user_text: str,
        *,
        system_prompt: str | None = None,
    ):
        return await self.agent.run(
            user_text=user_text,
            system_prompt=system_prompt,
        )
