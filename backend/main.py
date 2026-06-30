"""FastAPI backend for LiA Phase1."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.database import clear_history, get_history, init_db, save_message
from backend.llm import generate_reply
from backend.schemas import ChatRequest, ChatResponse


app = FastAPI(
    title="LiA Phase1 API",
    description="Backend API for the LiA personal AI secretary MVP.",
    version="0.1.0",
)

# CORS allows the Streamlit frontend to call this FastAPI backend.
# For local development, allowing localhost is enough.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    """Initialize the database when the backend starts."""

    init_db()


@app.get("/")
def health_check() -> dict:
    """Simple endpoint to confirm the backend is running."""

    return {"status": "ok", "message": "LiA backend is running."}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Receive a user message and return an AI assistant reply."""

    try:
        # Load previous messages for context.
        history = get_history(request.session_id)

        # Generate reply before saving the current user message.
        # The latest user message is added in llm.py.
        reply = generate_reply(history, request.message)

        # Save both user and assistant messages.
        save_message(request.session_id, "user", request.message)
        save_message(request.session_id, "assistant", reply)

        return ChatResponse(reply=reply, session_id=request.session_id)

    except Exception as exc:
        # Hide technical details from the frontend, but keep a useful message.
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.delete("/chat/{session_id}")
def reset_chat(session_id: str) -> dict:
    """Clear conversation history for one session."""

    clear_history(session_id)
    return {"status": "ok", "message": "Conversation history cleared."}
