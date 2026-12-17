from enum import Enum
from pydantic import BaseModel, ConfigDict


class TicketCategory(str, Enum):
    COMPLAINT = "complaint"
    REQUEST = "request"
    BILLING_ISSUE = "billing_issue"
    TECHNICAL_PROBLEM = "technical_problem"


class TicketClassificationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: TicketCategory


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class TicketPriorityResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    priority: TicketPriority