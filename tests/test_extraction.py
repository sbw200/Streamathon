from tafaqna_api.schemas import AgentResponse
from tafaqna_api.services.extraction import AgreementExtractionService


class FakeAgent:
    def __init__(self, reply: str) -> None:
        self.reply = reply

    async def run(self, *, user_text: str, system_prompt: str | None = None) -> AgentResponse:
        return AgentResponse(reply=self.reply)


async def _extract(reply: str, agreement_text: str):
    service = AgreementExtractionService(FakeAgent(reply))  # type: ignore[arg-type]
    return await service.extract(agreement_text)


def test_extraction_falls_back_when_model_returns_no_json():
    import asyncio

    extracted = asyncio.run(_extract("hello there", "hello"))

    assert extracted.suggested_flow == "needs_review"
    assert extracted.currency == "SAR"
    assert extracted.confidence == 0.0
    assert "billable_amount" in extracted.missing_fields


def test_extraction_accepts_null_currency_from_model():
    import asyncio

    extracted = asyncio.run(
        _extract(
            '{"customer":{"name":"Ahmed","phone":null,"email":null},"currency":null,"one_time_items":[],"recurring_items":[],"installments_requested":false,"installment_candidate_amount":null,"quoted_total_amount":null,"confidence":null,"evidence":[],"missing_fields":[],"notes":null,"suggested_flow":"needs_review"}',
            "hello",
        )
    )

    assert extracted.currency == "SAR"
    assert extracted.confidence == 0.0
