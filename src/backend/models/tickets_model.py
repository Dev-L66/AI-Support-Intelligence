from sqlalchemy import Column, Integer, String, Text, CheckConstraint, ForeignKey
from backend.config.database import Base
from sqlalchemy.orm import relationship


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    subject = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=False) 
    description = Column(Text, nullable=False)
    status = Column(String(20), default="open", nullable=False)
    category = Column(String(30), nullable=True)
    priority = Column(String(10), nullable=True)
    __table_args__ = (
    CheckConstraint(
        "status IN ('open', 'in_progress', 'resolved')",
        name="check_ticket_status"
    ),
    CheckConstraint(
            "category IS NULL OR category IN ('complaint', 'request', 'billing_issue', 'technical_problem')",
            name="check_ticket_category"
        ),
    CheckConstraint(
                    "priority IS NULL OR priority IN ('low', 'medium', 'high', 'urgent')",
                    name="check_ticket_priority"
                ),
)

    user = relationship("User",foreign_keys=[user_id], back_populates="tickets")
    assigned_agent = relationship("User",foreign_keys=[assigned_to], back_populates="assigned_tickets" )
    