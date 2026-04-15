from tafaqna_api.config import Settings
from tafaqna_api.schemas import (
    BillingDecision,
    CustomerDraft,
    ExtractedAgreement,
    OneTimeItem,
    RecurringItem,
)
from tafaqna_api.services.stream import StreamService


def build_settings() -> Settings:
    return Settings(
        stream_api_key_base64="test-token",
        stream_success_redirect_url="https://example.com/success",
        stream_failure_redirect_url="https://example.com/failure",
    )


def test_build_preview_actions_for_one_time_flow():
    service = StreamService(build_settings())
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed", phone="+966500000000"),
        one_time_items=[OneTimeItem(name="Repair", amount=800)],
        confidence=0.9,
    )
    decision = BillingDecision(
        flow_type="one_time",
        can_generate=True,
        reasons=["Only one-time charges were extracted."],
        one_time_total=800,
    )

    preview = service.build_preview_actions(extracted, decision)

    assert [action.path for action in preview] == ["/consumers", "/products", "/payment_links"]
    assert preview[-1].payload["organization_consumer_id"] == "__CONSUMER_ID__"
    assert preview[-1].payload["items"][0]["product_id"] == "__PRODUCT_0__"


def test_build_preview_actions_for_split_flow():
    service = StreamService(build_settings())
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        one_time_items=[OneTimeItem(name="Setup", amount=800)],
        recurring_items=[
            RecurringItem(
                name="Support",
                amount=150,
                interval_unit="month",
                interval_count=1,
            )
        ],
        confidence=0.95,
    )
    decision = BillingDecision(
        flow_type="split",
        can_generate=True,
        reasons=["Mixed charges."],
        one_time_total=800,
        recurring_total=150,
    )

    preview = service.build_preview_actions(extracted, decision)

    assert preview[-2].path == "/payment_links"
    assert preview[-1].path == "/payment_links"
    assert preview[-2].payload["custom_metadata"]["flow_type"] == "one_time"
    assert preview[-1].payload["custom_metadata"]["flow_type"] == "recurring"


def test_preview_rejects_unsupported_day_interval():
    service = StreamService(build_settings())
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        recurring_items=[
            RecurringItem(
                name="Daily plan",
                amount=50,
                interval_unit="day",
                interval_count=1,
            )
        ],
        confidence=0.9,
    )
    decision = BillingDecision(
        flow_type="recurring",
        can_generate=True,
        reasons=["Recurring only."],
        recurring_total=50,
    )

    try:
        service.build_preview_actions(extracted, decision)
    except ValueError as exc:
        assert "not supported" in str(exc)
    else:
        raise AssertionError("Expected unsupported interval to raise ValueError.")
