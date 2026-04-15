from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


FlowType = Literal[
    "one_time",
    "installments",
    "recurring",
    "split",
    "needs_review",
]


class CustomerDraft(BaseModel):
    name: str | None = None
    phone: str | None = None
    email: str | None = None


class OneTimeItem(BaseModel):
    name: str
    amount: float = Field(gt=0)


class RecurringItem(BaseModel):
    name: str
    amount: float = Field(gt=0)
    interval_unit: Literal["day", "week", "month", "year"] | None = None
    interval_count: int | None = Field(default=None, ge=1)


class ExtractedAgreement(BaseModel):
    customer: CustomerDraft = Field(default_factory=CustomerDraft)
    currency: str = "SAR"
    one_time_items: list[OneTimeItem] = Field(default_factory=list)
    recurring_items: list[RecurringItem] = Field(default_factory=list)
    installments_requested: bool = False
    installment_candidate_amount: float | None = Field(default=None, gt=0)
    quoted_total_amount: float | None = Field(default=None, gt=0)
    confidence: float = Field(ge=0, le=1)
    evidence: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    notes: str | None = None
    suggested_flow: FlowType | None = None

    @field_validator("currency", mode="before")
    @classmethod
    def default_currency(cls, value: str | None) -> str:
        if value is None:
            return "SAR"
        if isinstance(value, str):
            cleaned = value.strip().upper()
            return cleaned or "SAR"
        return "SAR"

    @field_validator("confidence", mode="before")
    @classmethod
    def default_confidence(cls, value: float | None) -> float:
        if value is None:
            return 0.0
        return value


class ExtractRequest(BaseModel):
    agreement_text: str = Field(min_length=1)
    system_prompt: str | None = None


class DecisionRequest(BaseModel):
    extracted: ExtractedAgreement


class AgentToolResult(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    result: Any = None


class AgentResponse(BaseModel):
    reply: str
    tool_results: list[AgentToolResult] = Field(default_factory=list)


class BillingDecision(BaseModel):
    flow_type: FlowType
    can_generate: bool
    reasons: list[str] = Field(default_factory=list)
    one_time_total: float = 0
    recurring_total: float = 0
    requires_customer_binding: bool = False


class AnalysisResponse(BaseModel):
    extracted: ExtractedAgreement
    decision: BillingDecision


class StreamActionPreview(BaseModel):
    label: str
    method: Literal["POST"]
    path: str
    payload: dict[str, Any]


class GeneratedLink(BaseModel):
    label: str
    type: Literal["one_time", "recurring"]
    url: str | None = None
    payment_link_id: str | None = None
    product_ids: list[str] = Field(default_factory=list)


class GenerateRequest(BaseModel):
    extracted: ExtractedAgreement
    decision: BillingDecision
    dry_run: bool = False


class GenerateResponse(BaseModel):
    dry_run: bool
    executed: bool
    flow_type: FlowType
    customer_binding_used: bool = False
    consumer_id: str | None = None
    generated_links: list[GeneratedLink] = Field(default_factory=list)
    preview_actions: list[StreamActionPreview] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
