# Project: Creator Deal Rooms

## Goal
Build a demo-ready web app that converts messy conversations into structured deal rooms with payment milestones.

## Core Flow
1. User pastes conversation
2. AI extracts deal structure
3. App creates deal room
4. User sends payment via Stream
5. UI updates payment status

## Tech Stack
- Frontend: React + Tailwind
- Backend: FastAPI (Python)
- Payments: Stream API (mock if needed)
- AI: OpenAI API

## Rules
- Always prioritize demo flow over completeness
- Do NOT over-engineer
- Keep components small and readable
- Use mock data if APIs are unavailable
- Do NOT rename core files unless necessary

## UI Requirements
- Clean, modern, minimal
- Mobile-friendly
- Arabic-ready (but English OK for demo)

## Data Model (Simplified)
DealRoom:
- id
- brief
- deliverables[]
- timeline
- payment_status
- messages[]

## Validation
- App must run locally
- `/demo` route must show full working flow
- No broken UI
- Payment simulation must work

## Output Expectations
- List changed files
- Explain logic briefly
- Highlight any incomplete parts