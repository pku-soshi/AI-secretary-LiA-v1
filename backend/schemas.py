"""Pydantic schemas for API request and response validation."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body sent from the frontend to the backend."""

    message: str = Field(..., min_length=1, description="User message")
    session_id: str = Field(..., min_length=1, description="Conversation session ID")


class ChatResponse(BaseModel):
    """Response body returned from the backend to the frontend."""

    reply: str
    session_id: str
