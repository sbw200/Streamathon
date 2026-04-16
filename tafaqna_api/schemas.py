from __future__ import annotations

from pydantic import BaseModel, Field


class ConversationRequest(BaseModel):
    conversation: str = Field(min_length=1)


class DealMessage(BaseModel):
    sender: str
    body: str


class Deliverable(BaseModel):
    title: str
    due: str


class PaymentMilestone(BaseModel):
    label: str
    amount: int = Field(ge=0)
    status: str


class DealRoom(BaseModel):
    id: str
    creator_name: str
    brand_name: str
    brief: str
    deliverables: list[Deliverable] = Field(default_factory=list)
    timeline: str
    payment_status: str
    messages: list[DealMessage] = Field(default_factory=list)
    milestones: list[PaymentMilestone] = Field(default_factory=list)
    total_amount: int = Field(ge=0)
    currency: str = "SAR"


class ExtractionResult(BaseModel):
    deliverables: list[str] = Field(default_factory=list)
    price_amount: int = Field(ge=0)
    price_currency: str = "SAR"
    price_label: str
    timeline: str


class AnalysisResponse(BaseModel):
    room: DealRoom
    extraction: ExtractionResult
    ai_mode: str
    extracted_fields: list[str]


class PaymentRequest(BaseModel):
    room: DealRoom


class PaymentResponse(BaseModel):
    room: DealRoom
    stream_reference: str
    stream_status: str
