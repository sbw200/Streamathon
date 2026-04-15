from __future__ import annotations

import inspect
import json
from dataclasses import dataclass
from typing import Any, Awaitable, Callable

from openai import AsyncOpenAI

from tafaqna_api.schemas import AgentResponse, AgentToolResult

ToolHandler = Callable[..., Any] | Callable[..., Awaitable[Any]]


@dataclass(slots=True)
class ToolDefinition:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: ToolHandler


class GroqAgent:
    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str = "https://api.groq.com/openai/v1",
        temperature: float = 0.2,
        system_prompt: str | None = None,
        max_tool_rounds: int = 4,
    ) -> None:
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.temperature = temperature
        self.system_prompt = system_prompt
        self.max_tool_rounds = max_tool_rounds
        self._tools: dict[str, ToolDefinition] = {}

    def register_tool(
        self,
        *,
        name: str,
        description: str,
        parameters: dict[str, Any],
        handler: ToolHandler,
    ) -> None:
        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler,
        )

    def _build_tool_payload(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self._tools.values()
        ]

    async def _call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        tool = self._tools[name]
        result = tool.handler(**arguments)
        if inspect.isawaitable(result):
            return await result
        return result

    async def run(
        self,
        *,
        user_text: str,
        system_prompt: str | None = None,
        conversation: list[dict[str, Any]] | None = None,
    ) -> AgentResponse:
        messages: list[dict[str, Any]] = []
        active_system_prompt = system_prompt or self.system_prompt

        if active_system_prompt:
            messages.append({"role": "system", "content": active_system_prompt})
        if conversation:
            messages.extend(conversation)
        messages.append({"role": "user", "content": user_text})

        tool_results: list[AgentToolResult] = []
        tools = self._build_tool_payload()

        for _ in range(self.max_tool_rounds + 1):
            request_kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
            }
            if tools:
                request_kwargs["tools"] = tools
                request_kwargs["tool_choice"] = "auto"

            response = await self.client.chat.completions.create(
                **request_kwargs,
            )
            assistant_message = response.choices[0].message
            assistant_record: dict[str, Any] = {
                "role": "assistant",
                "content": assistant_message.content or "",
            }

            if assistant_message.tool_calls:
                assistant_record["tool_calls"] = [
                    {
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in assistant_message.tool_calls
                ]

            messages.append(assistant_record)

            if not assistant_message.tool_calls:
                return AgentResponse(
                    reply=(assistant_message.content or "").strip(),
                    tool_results=tool_results,
                )

            for tool_call in assistant_message.tool_calls:
                raw_arguments = tool_call.function.arguments or "{}"
                arguments = json.loads(raw_arguments)
                result = await self._call_tool(tool_call.function.name, arguments)
                tool_results.append(
                    AgentToolResult(
                        tool_name=tool_call.function.name,
                        arguments=arguments,
                        result=result,
                    )
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

        raise RuntimeError("Groq agent exceeded the configured tool-call rounds.")
