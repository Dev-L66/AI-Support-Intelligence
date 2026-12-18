from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Optional
from enum import StrEnum
from backend.schemas.ticket_classifier_schema import TicketCategory, TicketPriority


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    subject : str = Field(min_length=3, max_length=255)
    description : str = Field(min_length=10, max_length=255)
    customer_email : EmailStr
    status: TicketStatus
    category: TicketCategory | None = None 
    priority: TicketPriority | None = None

class CreateTicket(BaseModel):
    subject : str = Field(min_length=3, max_length=255)
    description : str = Field(min_length=10, max_length=255)
    customer_email : EmailStr = Field()
    

class UpdateTicket(BaseModel):
    subject: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=3, max_length=255)
    status : TicketStatus | None = None