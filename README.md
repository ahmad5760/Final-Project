# AI Healthcare Support Agent

This project is a FastAPI-based prototype for an AI Healthcare Support Agent. It combines an LLM-powered assistant (Google Gemini via `google-genai`) with a simple PostgreSQL-backed patient/appointment store to handle common patient inquiries such as scheduling, refill requests, and general medical guidance.

## Key capabilities
- Maintain patient context across a chat session.
- Retrieve patient appointments and book new ones via SQLAlchemy models.
- Provide standardized medical guidance (non-diagnostic) from a small knowledge base.
- FastAPI API surface with `/chat` for agent interaction and `/` for health checks.

## Architecture (high level)
- **Channels**: HTTP clients/web or mobile can call the FastAPI service.
- **Routing/API**: FastAPI handles requests; startup initializes DB schema and seed data.
- **LLM Reasoning**: Gemini (google-genai) chat with automatic function calling to registered tools.
- **Tools/Actions**: Python callables for appointment lookup/booking and guideline retrieval.
- **Data Layer**: PostgreSQL via SQLAlchemy models (`Patient`, `Appointment`); connection string from `.env`.
- **Config/Secrets**: `.env` holds `DATABASE_URL` and `GOOGLE_API_KEY`.

## Setup
1) Install dependencies (ideally inside the provided `virtual` environment):  
   `python -m pip install -r requirements.txt`
2) Ensure `.env` is present with `DATABASE_URL` and `GOOGLE_API_KEY`.
3) Run the server:  
   `python main.py`  
   Or specify a custom port if 8000 is busy:  
   `python -m uvicorn main:app --host 0.0.0.0 --port 8001`

## API
- `POST /chat` with JSON `{ "patient_id": <int>, "message": "<user text>" }` → `{ "response": "<agent reply>" }`
- `GET /` returns a simple health payload.

## Notes
- This is a prototype; for production, add robust authN/Z, auditing, PHI handling, rate limits, retries, and monitoring.
- Replace the in-memory session store with a persistent/session-aware store for scale.
