from __future__ import annotations

from tafaqna_api.config import Settings
from tafaqna_api.schemas import AnalysisResponse, BillingDecision, ExtractedAgreement
from tafaqna_api.services.decision import decide_billing_flow
from tafaqna_api.services.extraction import AgreementExtractionService
from tafaqna_api.services.groq_agent import GroqAgent


class TafaqnaAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.agent = GroqAgent(
            api_key=settings.groq_api_key or "",
            model=settings.groq_model,
            base_url=settings.groq_base_url,
            temperature=settings.groq_temperature,
            system_prompt=settings.extraction_system_prompt,
        )
        self.extraction_service = AgreementExtractionService(self.agent)

    async def extract_agreement(
        self,
        agreement_text: str,
        *,
        system_prompt: str | None = None,
    ) -> ExtractedAgreement:
        return await self.extraction_service.extract(
            agreement_text,
            system_prompt=system_prompt,
        )

    def decide_billing_flow(self, extracted: ExtractedAgreement) -> BillingDecision:
        return decide_billing_flow(extracted)

    async def analyze_agreement(
        self,
        agreement_text: str,
        *,
        system_prompt: str | None = None,
    ) -> AnalysisResponse:
        extracted = await self.extract_agreement(
            agreement_text,
            system_prompt=system_prompt,
        )
        return AnalysisResponse(
            extracted=extracted,
            decision=self.decide_billing_flow(extracted),
        )
