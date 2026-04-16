# Creator Deal Rooms

Demo-first web app that turns messy creator-brand conversations into structured deal rooms with payment milestones.

## Stack

- Frontend: React + Tailwind, served by FastAPI at `/demo`
- Backend: FastAPI
- AI extraction: mocked deterministic parser for local demo flow
- Payments: mocked Stream payment simulation

## Run locally

```bash
python -m pip install -e ".[dev]"
uvicorn tafaqna_api.main:app --reload
```

Open `http://127.0.0.1:8000/demo`.

Run `uvicorn` from the repository root, not from inside `tafaqna_api/`.

## Validation

```bash
pytest tests/test_demo.py
```

The current demo intentionally uses:

- mock AI extraction instead of a live OpenAI call
- mock Stream payment capture instead of a live payment integration
- CDN-hosted React and Tailwind for the frontend shell
