from tafaqna_api.services.waha import parse_waha_message


def test_parse_waha_message_reads_basic_text_payload():
    payload = {
        "event": "message",
        "payload": {
            "messages": [
                {
                    "key": {
                        "id": "ABC123",
                        "remoteJid": "966500000000@c.us",
                        "fromMe": False,
                    },
                    "pushName": "Ahmed",
                    "message": {
                        "conversation": "Create invoice for Ahmed for 120 SAR",
                    },
                }
            ]
        },
    }

    parsed = parse_waha_message(payload)

    assert parsed.event == "message"
    assert parsed.message_id == "ABC123"
    assert parsed.chat_id == "966500000000@c.us"
    assert parsed.push_name == "Ahmed"
    assert parsed.text == "Create invoice for Ahmed for 120 SAR"
    assert parsed.from_me is False
