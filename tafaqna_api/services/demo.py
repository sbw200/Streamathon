from __future__ import annotations

import re
from uuid import uuid4

from tafaqna_api.schemas import (
    AnalysisResponse,
    DealMessage,
    DealRoom,
    Deliverable,
    ExtractionResult,
    PaymentMilestone,
    PaymentResponse,
)

MONEY_RE = re.compile(
    r"(?:(?P<currency_before>SAR|USD|AED)\s*(?P<amount_before>\d[\d,]*)|(?P<amount_after>\d[\d,]*)\s*(?P<currency_after>SAR|USD|AED))",
    re.IGNORECASE,
)
CURRENCY_RE = re.compile(r"\b(SAR|USD|AED)\b", re.IGNORECASE)
SPEAKER_RE = re.compile(r"^(?P<speaker>[^:]{2,40}):\s*(?P<body>.+)$")
DELIVERABLE_RE = re.compile(
    r"(?P<count>\d+)\s*(?P<item>posts?|stories?|story(?:\s+frames?)?|reels?|videos?|captions?)",
    re.IGNORECASE,
)
DELIVERABLE_HINTS = ("reel", "story", "post", "video", "usage", "revision", "caption", "brief")
TIMELINE_HINTS = ("by ", "before ", "deliver", "timeline", "within ", "launch", "friday", "monday", "tuesday")
CREATOR_HINTS = ("creator", "influencer", "talent", "content", "\u0635\u0627\u0646\u0639")
BRAND_HINTS = ("brand", "agency", "client", "\u0627\u0644\u0639\u0644\u0627\u0645\u0629")
PAYMENT_HINTS = ("sar", "usd", "aed", "budget", "pay", "payment", "deposit", "upfront")


def _clean_lines(conversation: str) -> list[str]:
    return [line.strip() for line in conversation.splitlines() if line.strip()]


def _extract_messages(lines: list[str]) -> list[DealMessage]:
    messages: list[DealMessage] = []
    for line in lines:
        match = SPEAKER_RE.match(line)
        if match:
            messages.append(
                DealMessage(
                    sender=match.group("speaker").strip(),
                    body=match.group("body").strip(),
                )
            )
        else:
            messages.append(DealMessage(sender="Conversation", body=line))
    return messages


def _amount_from_match(match: re.Match[str]) -> int:
    raw_amount = match.group("amount_before") or match.group("amount_after") or "0"
    return int(raw_amount.replace(",", ""))


def _normalize_deliverable_item(item: str) -> str:
    normalized = item.lower().strip()
    if normalized.startswith("story"):
        return "story frames" if "frame" in normalized else "stories"
    if normalized.startswith("post"):
        return "posts"
    if normalized.startswith("reel"):
        return "reels"
    if normalized.startswith("video"):
        return "videos"
    if normalized.startswith("caption"):
        return "captions"
    return normalized


def _format_deliverable_label(count: int, item: str) -> str:
    if count != 1:
        return f"{count} {item}"
    singular_map = {
        "posts": "post",
        "stories": "story",
        "story frames": "story frame",
        "reels": "reel",
        "videos": "video",
        "captions": "caption",
    }
    return f"{count} {singular_map.get(item, item)}"


def _extract_deliverable_labels(lines: list[str]) -> list[str]:
    labels: list[str] = []
    seen: set[str] = set()
    for line in lines:
        for match in DELIVERABLE_RE.finditer(line):
            count = int(match.group("count"))
            item = _normalize_deliverable_item(match.group("item"))
            label = _format_deliverable_label(count, item)
            if label not in seen:
                seen.add(label)
                labels.append(label)
    return labels


def _participants(messages: list[DealMessage]) -> tuple[str, str]:
    unique_speakers: list[str] = []
    for message in messages:
        if message.sender not in unique_speakers and message.sender != "Conversation":
            unique_speakers.append(message.sender)

    creator = next(
        (
            speaker
            for speaker in unique_speakers
            if any(hint in speaker.lower() for hint in CREATOR_HINTS)
        ),
        None,
    )
    brand = next(
        (
            speaker
            for speaker in unique_speakers
            if any(hint in speaker.lower() for hint in BRAND_HINTS)
        ),
        None,
    )

    if creator is None:
        creator = unique_speakers[1] if len(unique_speakers) > 1 else unique_speakers[0] if unique_speakers else "Creator"
    if brand is None:
        brand = unique_speakers[0] if unique_speakers else "Brand"

    return creator, brand


def _extract_currency(conversation: str) -> str:
    match = CURRENCY_RE.search(conversation)
    if not match:
        return "SAR"
    return match.group(1).upper()


def _extract_timeline(lines: list[str], deliverables: list[Deliverable]) -> str:
    for line in lines:
        lower_line = line.lower()
        if any(hint in lower_line for hint in TIMELINE_HINTS):
            return line
    if deliverables:
        return deliverables[0].due
    return "Timeline to be confirmed in the room"


def _extract_deliverables(lines: list[str]) -> list[Deliverable]:
    deliverable_labels = _extract_deliverable_labels(lines)
    timeline = _extract_timeline(lines, [])

    if deliverable_labels:
        return [Deliverable(title=label, due=timeline) for label in deliverable_labels[:4]]

    deliverables: list[Deliverable] = []
    for line in lines:
        lower_line = line.lower()
        if not any(hint in lower_line for hint in DELIVERABLE_HINTS):
            continue
        due = "To be confirmed"
        for token in ("by ", "before ", "within "):
            if token in lower_line:
                due = line[line.lower().index(token):].strip().rstrip(".")
                break
        deliverables.append(Deliverable(title=line, due=due))

    if deliverables:
        return deliverables[:4]

    return [Deliverable(title="1 campaign deliverable package", due="Within the agreed timeline")]


def _extract_amounts(lines: list[str]) -> list[int]:
    amounts: list[int] = []
    for line in lines:
        lower_line = line.lower()
        if not any(token in lower_line for token in PAYMENT_HINTS):
            continue
        for match in MONEY_RE.finditer(line):
            amount = _amount_from_match(match)
            if amount > 0:
                amounts.append(amount)
    return amounts


def _build_milestones(lines: list[str]) -> list[PaymentMilestone]:
    milestones: list[PaymentMilestone] = []
    for line in lines:
        matches = list(MONEY_RE.finditer(line))
        if not matches:
            continue
        lower_line = line.lower()
        line_amounts = [_amount_from_match(match) for match in matches]
        if len(line_amounts) > 2 and line_amounts[0] == sum(line_amounts[1:]):
            line_amounts = line_amounts[1:]
        elif (
            len(line_amounts) == 2
            and line_amounts[0] > line_amounts[1]
            and any(keyword in lower_line for keyword in ("deposit", "upfront", "advance", "booking"))
            and any(keyword in lower_line for keyword in ("after", "final", "approval", "delivery", "completion"))
        ):
            remainder = line_amounts[0] - line_amounts[1]
            if remainder > 0:
                line_amounts = [line_amounts[1], remainder]

        for index, amount in enumerate(line_amounts):
            label = "Payment milestone"
            if any(keyword in lower_line for keyword in ("deposit", "upfront", "advance", "booking")) and index == 0:
                label = "Deposit"
            elif len(line_amounts) > 1 and index == len(line_amounts) - 1:
                label = "Final delivery"
            elif any(keyword in lower_line for keyword in ("delivery", "final", "completion", "approve", "live")):
                label = "Final delivery"
            elif "50%" in lower_line:
                label = "50% milestone"
            milestones.append(PaymentMilestone(label=label, amount=amount, status="pending"))

    if milestones:
        return milestones[:3]

    amounts = _extract_amounts(lines)
    fallback_total = amounts[0] if amounts else 2500
    return [PaymentMilestone(label="Full payment", amount=fallback_total, status="pending")]


def _compose_brief(creator: str, brand: str, deliverables: list[Deliverable]) -> str:
    deliverable_count = len(deliverables)
    noun = "deliverable" if deliverable_count == 1 else "deliverables"
    return f"{brand} is commissioning {creator} for {deliverable_count} sponsored {noun}."


def _build_extraction_result(
    deliverables: list[Deliverable],
    total_amount: int,
    currency: str,
    timeline: str,
) -> ExtractionResult:
    return ExtractionResult(
        deliverables=[deliverable.title for deliverable in deliverables],
        price_amount=total_amount,
        price_currency=currency,
        price_label=f"{total_amount:,} {currency}",
        timeline=timeline,
    )


def analyze_conversation(conversation: str) -> AnalysisResponse:
    lines = _clean_lines(conversation)
    messages = _extract_messages(lines)
    creator_name, brand_name = _participants(messages)
    deliverables = _extract_deliverables(lines)
    milestones = _build_milestones(lines)
    total_amount = sum(milestone.amount for milestone in milestones)
    timeline = _extract_timeline(lines, deliverables)
    currency = _extract_currency(conversation)
    room = DealRoom(
        id=f"room-{uuid4().hex[:8]}",
        creator_name=creator_name,
        brand_name=brand_name,
        brief=_compose_brief(creator_name, brand_name, deliverables),
        deliverables=deliverables,
        timeline=timeline,
        payment_status="pending",
        messages=messages,
        milestones=milestones,
        total_amount=total_amount,
        currency=currency,
    )
    return AnalysisResponse(
        room=room,
        extraction=_build_extraction_result(deliverables, total_amount, currency, timeline),
        ai_mode="mock-extraction",
        extracted_fields=[
            "brief",
            "deliverables",
            "price",
            "timeline",
            "payment_status",
            "messages",
        ],
    )


def simulate_stream_payment(room: DealRoom) -> PaymentResponse:
    paid_milestones = [milestone.model_copy(update={"status": "paid"}) for milestone in room.milestones]
    paid_room = room.model_copy(
        update={
            "payment_status": "paid",
            "milestones": paid_milestones,
        }
    )
    return PaymentResponse(
        room=paid_room,
        stream_reference=f"stream_demo_{uuid4().hex[:10]}",
        stream_status="captured",
    )
