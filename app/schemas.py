from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

LeadStatus = Literal["nuevo", "contactado", "propuesta", "ganado", "perdido"]


class LeadCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: Optional[str] = Field(default=None, max_length=160)
    phone: Optional[str] = Field(default=None, max_length=40)
    source: str = Field(default="manual", max_length=60)
    status: LeadStatus = "nuevo"


class LeadStatusUpdate(BaseModel):
    status: LeadStatus


class NoteCreate(BaseModel):
    note: str = Field(..., min_length=1, max_length=1000)


class LeadNoteOut(BaseModel):
    id: int
    lead_id: int
    note: str
    created_at: datetime


class LeadOut(BaseModel):
    id: int
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    source: str
    status: str
    created_at: datetime
    updated_at: datetime