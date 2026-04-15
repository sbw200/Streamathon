# Tafaqna API

Minimal Python backend for the Tafaqna MVP:

- extract billing terms from finalized agreement text
- decide the valid Stream billing flow with deterministic rules
- preview and generate Stream payloads and payment links
- expose a thin built-in demo UI at `/`

The app is intentionally stateless for the hackathon MVP.

## Project layout

```text
tafaqna_api/
  agents/
  services/
  config.py
  main.py
  schemas.py
tests/
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn tafaqna_api.main:app --reload
```

## Environment variables

Important ones:

- `TAFAQNA_GROQ_API_KEY`: required for extraction
- `TAFAQNA_GROQ_MODEL`: defaults to `qwen/qwen3-32b`
- `TAFAQNA_GROQ_BASE_URL`: defaults to Groq's OpenAI-compatible endpoint
- `TAFAQNA_STREAM_API_KEY_BASE64`: preferred Stream auth token
- `TAFAQNA_STREAM_API_KEY` + `TAFAQNA_STREAM_API_SECRET`: optional alternative to build the token
- `TAFAQNA_STREAM_SUCCESS_REDIRECT_URL` / `TAFAQNA_STREAM_FAILURE_REDIRECT_URL`: optional checkout redirects

## Endpoints

### Health

```bash
curl http://127.0.0.1:8000/health
```

### Extract agreement terms

```bash
curl -X POST http://127.0.0.1:8000/extract \
  -H "Content-Type: application/json" \
  -d '{
    "agreement_text": "Ahmed agreed to pay 800 SAR now for repair, then 120 SAR monthly for maintenance."
  }'
```

### Decide billing flow from approved extracted data

```bash
curl -X POST http://127.0.0.1:8000/decide \
  -H "Content-Type: application/json" \
  -d '{
    "extracted": {
      "customer": {"name": "Ahmed", "phone": null, "email": null},
      "currency": "SAR",
      "one_time_items": [{"name": "Repair", "amount": 800}],
      "recurring_items": [{"name": "Maintenance", "amount": 120, "interval_unit": "month", "interval_count": 1}],
      "installments_requested": false,
      "installment_candidate_amount": null,
      "quoted_total_amount": 920,
      "confidence": 0.95,
      "evidence": ["800 now", "120 monthly"],
      "missing_fields": [],
      "notes": null,
      "suggested_flow": "split"
    }
  }'
```

### Extract and decide in one call

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "agreement_text": "Customer agreed to pay 1200 SAR for repair in installments."
  }'
```

### Preview or generate Stream links

```bash
curl -X POST http://127.0.0.1:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "dry_run": true,
    "decision": {
      "flow_type": "split",
      "can_generate": true,
      "reasons": ["Mixed one-time and recurring charges must be split into separate Stream flows."],
      "one_time_total": 800,
      "recurring_total": 150,
      "requires_customer_binding": false
    },
    "extracted": {
      "customer": {"name": "Ahmed", "phone": "+966500000000", "email": null},
      "currency": "SAR",
      "one_time_items": [{"name": "Maintenance setup", "amount": 800}],
      "recurring_items": [{"name": "Support contract", "amount": 150, "interval_unit": "month", "interval_count": 1}],
      "installments_requested": false,
      "installment_candidate_amount": null,
      "quoted_total_amount": 950,
      "confidence": 0.96,
      "evidence": ["800 now", "150 monthly"],
      "missing_fields": [],
      "notes": null,
      "suggested_flow": "split"
    }
  }'
```

## Current scope

This repo now covers:

- LLM extraction to strict JSON
- deterministic decision rules:
  - `one_time`
  - `installments`
  - `recurring`
  - `split`
  - `needs_review`
- Stream preview mode for generated payloads
- real Stream generation for `one_time`, `recurring`, and `split`
- thin built-in demo UI with editable review and Arabic/English demo agreements

It does not yet cover webhook handling or live payment status updates.
