from __future__ import annotations

from tafaqna_api.schemas import BillingDecision, ExtractedAgreement


MIN_INSTALLMENT_AMOUNT = 100
MIN_TOTAL_FOR_INSTALLMENTS = MIN_INSTALLMENT_AMOUNT * 2


def decide_billing_flow(extracted: ExtractedAgreement) -> BillingDecision:
    one_time_total = sum(item.amount for item in extracted.one_time_items)
    recurring_total = sum(item.amount for item in extracted.recurring_items)

    if one_time_total == 0 and recurring_total == 0:
        return BillingDecision(
            flow_type="needs_review",
            can_generate=False,
            reasons=["No billable amount was extracted."],
        )

    if recurring_total > 0:
        for item in extracted.recurring_items:
            if not item.interval_unit or not item.interval_count:
                return BillingDecision(
                    flow_type="needs_review",
                    can_generate=False,
                    reasons=["Recurring item is missing interval details."],
                    one_time_total=one_time_total,
                    recurring_total=recurring_total,
                )

    if one_time_total > 0 and recurring_total > 0:
        return BillingDecision(
            flow_type="split",
            can_generate=True,
            reasons=[
                "Mixed one-time and recurring charges must be split into separate Stream flows."
            ],
            one_time_total=one_time_total,
            recurring_total=recurring_total,
        )

    if recurring_total > 0 and one_time_total == 0:
        return BillingDecision(
            flow_type="recurring",
            can_generate=True,
            reasons=["Only recurring charges were extracted."],
            recurring_total=recurring_total,
        )

    if extracted.installments_requested:
        if one_time_total >= MIN_TOTAL_FOR_INSTALLMENTS:
            return BillingDecision(
                flow_type="installments",
                can_generate=True,
                reasons=[
                    "One-time charge with installment request and an eligible total amount."
                ],
                one_time_total=one_time_total,
            )

        return BillingDecision(
            flow_type="needs_review",
            can_generate=False,
            reasons=[
                "Installments were requested but the total amount may be too low to support them safely."
            ],
            one_time_total=one_time_total,
        )

    return BillingDecision(
        flow_type="one_time",
        can_generate=True,
        reasons=["Only one-time charges were extracted."],
        one_time_total=one_time_total,
    )
