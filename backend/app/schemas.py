from typing import Optional

from pydantic import BaseModel


class InteractionBase(BaseModel):
    hcp_name: str
    interaction_type: Optional[str] = "Meeting"
    interaction_date: Optional[str] = None
    products_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    summary: Optional[str] = None
    key_topics: Optional[str] = None
    follow_up: Optional[str] = None
    raw_notes: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[str] = None
    products_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    summary: Optional[str] = None
    key_topics: Optional[str] = None
    follow_up: Optional[str] = None
    raw_notes: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
