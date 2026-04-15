# Tafaqna API

Small local Python API for Tafaqna with:

- WAHA webhook receiving
- WAHA send-message functions
- Groq-backed LLM agent with local tool-calling support

## Why no SQLite or Redis?

They are not needed for the local MVP you asked for.

- `SQLite` is useful later if you want message history, idempotency, or audit logs.
- `Redis` is useful later for queues, rate limiting, or temporary conversation state.

Right now the app is intentionally stateless.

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

Use the values in `.env.example`.

Important ones:

- `TAFAQNA_WAHA_BASE_URL`: your WAHA instance, for example `http://localhost:3000`
- `TAFAQNA_WAHA_SESSION`: WAHA session name
- `TAFAQNA_WAHA_API_KEY`: optional, only if your WAHA instance requires it
- `TAFAQNA_GROQ_API_KEY`: required for the Groq agent
- `TAFAQNA_GROQ_MODEL`: defaults to `qwen/qwen3-32b`
- `TAFAQNA_AUTO_REPLY_WITH_AGENT`: if `true`, incoming WAHA webhooks can auto-generate and send a reply

## Endpoints

### Health

```bash
curl http://127.0.0.1:8000/health
```

### Send a WhatsApp message through WAHA

```bash
curl -X POST http://127.0.0.1:8000/messages/send \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "966500000000@c.us",
    "text": "Hello from Tafaqna"
  }'
```

### Receive WAHA webhook locally

Point WAHA webhooks to:

```text
POST http://<your-machine>:8000/webhooks/waha
```

Example payload shape this parser handles:

```json
{
  "event": "message",
  "payload": {
    "messages": [
      {
        "key": {
          "id": "ABC123",
          "remoteJid": "966500000000@c.us",
          "fromMe": false
        },
        "pushName": "Ahmed",
        "message": {
          "conversation": "Create invoice for Ahmed for 120 SAR"
        }
      }
    ]
  }
}
```

### Test the Groq agent directly

```bash
curl -X POST http://127.0.0.1:8000/agent/reply \
  -H "Content-Type: application/json" \
  -d '{
    "user_text": "Customer Ahmed wants a payment link for 120 SAR",
    "chat_id": "966500000000@c.us"
  }'
```

## Adding Stream later

The Groq agent already supports local tool calls. The next step is to register a tool such as:

```python
agent.register_tool(
    name="create_invoice_link",
    description="Create a Stream payment link for a customer.",
    parameters={
        "type": "object",
        "properties": {
            "customer_name": {"type": "string"},
            "amount": {"type": "number"},
            "currency": {"type": "string"}
        },
        "required": ["customer_name", "amount"]
    },
    handler=create_invoice_link,
)
```

Then the model can choose that tool instead of generating unsafe shell commands.
