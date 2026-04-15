from __future__ import annotations

import json

from pydantic import ValidationError

from tafaqna_api.schemas import ExtractedAgreement
from tafaqna_api.services.groq_agent import GroqAgent


def _extract_json_blob(raw_text: str) -> str:
    text = raw_text.strip()

    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1]).strip()
            if text.lower().startswith("json"):
                text = text[4:].strip()

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("Model response did not contain a valid JSON object.")
    return text[start : end + 1]


class AgreementExtractionService:
    def __init__(self, agent: GroqAgent) -> None:
        self.agent = agent

    async def extract(
        self,
        agreement_text: str,
        *,
        system_prompt: str | None = None,
    ) -> ExtractedAgreement:
        response = await self.agent.run(
            user_text=agreement_text,
            system_prompt=system_prompt,
        )
        try:
            payload = json.loads(_extract_json_blob(response.reply))
            return ExtractedAgreement.model_validate(payload)
        except (ValueError, json.JSONDecodeError, ValidationError) as exc:
            return ExtractedAgreement(
                currency="SAR",
                confidence=0.0,
                evidence=[agreement_text] if agreement_text.strip() else [],
                missing_fields=["billable_amount", "billing_structure"],
                notes=f"Extraction needs review: {exc}",
                suggested_flow="needs_review",
            )
