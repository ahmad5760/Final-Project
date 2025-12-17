from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ai_agent import process_user_message
from db_config import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Healthcare Agent", lifespan=lifespan)

# Request Model
class ChatRequest(BaseModel):
    patient_id: int
    message: str

# Response Model
class ChatResponse(BaseModel):
    response: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main endpoint for the chat interface.
    """
    try:
        # Pass to AI Agent Logic
        ai_reply = process_user_message(request.patient_id, request.message)
        return ChatResponse(response=ai_reply)
    except Exception as e:
        # In production, log this error
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"status": "System Operational"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7000)
