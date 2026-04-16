from fastapi.testclient import TestClient

from tafaqna_api.main import app


client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_favicon_loads() -> None:
    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")


def test_demo_page_loads() -> None:
    response = client.get("/demo")

    assert response.status_code == 200
    assert "Creator Deal Rooms Demo" in response.text
    assert "Static demo deal room" in response.text
    assert "Structured Output" in response.text
    assert "Brief" in response.text
    assert "Deliverables" in response.text
    assert "Timeline" in response.text
    assert "Payment" in response.text


def test_compact_input_extracts_structured_output() -> None:
    response = client.post(
        "/api/demo/analyze",
        json={"conversation": "2 posts and 3 stories for 2000 SAR"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["extraction"]["deliverables"] == ["2 posts", "3 stories"]
    assert payload["extraction"]["price_amount"] == 2000
    assert payload["extraction"]["price_currency"] == "SAR"
    assert payload["extraction"]["timeline"] == "Timeline to be confirmed in the room"


def test_mock_flow_extracts_and_marks_payment_paid() -> None:
    analyze = client.post(
        "/api/demo/analyze",
        json={
            "conversation": (
                "Brand: We need 1 reel for launch.\n"
                "Creator: I can deliver by Friday.\n"
                "Brand: Budget is 3000 SAR with 1500 SAR upfront and 1500 after approval."
            )
        },
    )

    assert analyze.status_code == 200
    payload = analyze.json()
    assert payload["room"]["payment_status"] == "pending"
    assert payload["room"]["deliverables"]
    assert payload["extraction"]["deliverables"]
    assert payload["extraction"]["price_amount"] == 3000

    pay = client.post("/api/demo/pay", json={"room": payload["room"]})

    assert pay.status_code == 200
    paid = pay.json()
    assert paid["room"]["payment_status"] == "paid"
    assert paid["stream_status"] == "captured"
