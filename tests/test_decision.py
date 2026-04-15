from tafaqna_api.schemas import (
    BillingDecision,
    CustomerDraft,
    ExtractedAgreement,
    OneTimeItem,
    RecurringItem,
)
from tafaqna_api.services.decision import decide_billing_flow


def test_decide_one_time_flow():
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        one_time_items=[OneTimeItem(name="Repair", amount=800)],
        confidence=0.95,
    )

    decision = decide_billing_flow(extracted)

    assert isinstance(decision, BillingDecision)
    assert decision.flow_type == "one_time"
    assert decision.can_generate is True
    assert decision.one_time_total == 800


def test_decide_installments_flow():
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        one_time_items=[OneTimeItem(name="Repair", amount=1200)],
        installments_requested=True,
        installment_candidate_amount=1200,
        confidence=0.95,
    )

    decision = decide_billing_flow(extracted)

    assert decision.flow_type == "installments"
    assert decision.can_generate is True


def test_decide_split_flow():
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        one_time_items=[OneTimeItem(name="Repair", amount=800)],
        recurring_items=[
            RecurringItem(
                name="Maintenance",
                amount=120,
                interval_unit="month",
                interval_count=1,
            )
        ],
        confidence=0.95,
    )

    decision = decide_billing_flow(extracted)

    assert decision.flow_type == "split"
    assert decision.can_generate is True
    assert decision.one_time_total == 800
    assert decision.recurring_total == 120


def test_decide_recurring_needs_interval_details():
    extracted = ExtractedAgreement(
        customer=CustomerDraft(name="Ahmed"),
        recurring_items=[RecurringItem(name="Plan", amount=120)],
        confidence=0.8,
    )

    decision = decide_billing_flow(extracted)

    assert decision.flow_type == "needs_review"
    assert decision.can_generate is False


def test_decide_empty_payload_needs_review():
    extracted = ExtractedAgreement(confidence=0.2)

    decision = decide_billing_flow(extracted)

    assert decision.flow_type == "needs_review"
    assert decision.can_generate is False
