from flask import Flask, request, jsonify
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv(Path(__file__).with_name(".env"))

WAHA_URL = "http://localhost:3000"
WAHA_API_KEY = os.getenv("WAHA_API_KEY")
SESSION_NAME = "default"

if not WAHA_API_KEY:
    raise RuntimeError("WAHA_API_KEY is not set")

ALLOWED_SENDERS = {
    "966557341091@c.us",
    "916005666869@c.us",
    "966553345621@c.us",
    "966591498100@c.us",
    "966582495343@c.us"
}

def first_non_empty(*values):
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None

def extract_sender(payload: dict) -> str | None:
    return first_non_empty(
        payload.get("from"),
        payload.get("chatId"),
        payload.get("author"),
        payload.get("participant"),
    )

def extract_text(payload: dict) -> str:
    return first_non_empty(
        payload.get("body"),
        payload.get("text"),
        payload.get("caption"),
    ) or ""

def extract_name(payload: dict) -> str:
    sender = extract_sender(payload) or "unknown"
    return (
        first_non_empty(
            payload.get("notifyName"),
            payload.get("pushName"),
            payload.get("name"),
            payload.get("senderName"),
        )
        or sender.split("@", 1)[0]
    )

def send_text(chat_id: str, text: str) -> None:
    url = f"{WAHA_URL}/api/sendText"
    headers = {
        "X-Api-Key": WAHA_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "session": SESSION_NAME,
        "chatId": chat_id,
        "text": text,
    }
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()

@app.route("/bot", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    event = data.get("event", "unknown")
    payload = data.get("payload", {}) if isinstance(data.get("payload"), dict) else {}

    if event in {"message", "message.any"}:
        sender = extract_sender(payload)
        text = extract_text(payload)
        sender_name = extract_name(payload)
        from_me = payload.get("fromMe", False)

        if from_me:
            return jsonify({"status": "ignored self"})

        if not sender or not sender.endswith("@c.us"):
            return jsonify({"status": "ignored non-private"})

        if sender not in ALLOWED_SENDERS:
            return jsonify({"status": "not allowed"})

        if not text.strip():
            return jsonify({"status": "empty"})

        print(f"Incoming from {sender_name} ({sender}): {text}", flush=True)
        #send_text(sender, f"You said: {text}")
        return jsonify({"status": "ok"})

    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
