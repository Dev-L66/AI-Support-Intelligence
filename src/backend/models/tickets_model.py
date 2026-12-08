from sqlalchemy import Column, Integer, String, Text, CheckConstraint, ForeignKey
from backend.config.database import Base
from sqlalchemy.orm import relationship


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=False) 
    description = Column(Text, nullable=False)
    status = Column(String(20), default="open", nullable=False)
    __table_args__ = (
    CheckConstraint(
        "status IN ('open', 'in_progress', 'resolved')",
        name="check_ticket_status"
    ),
)

    user = relationship("User", back_populates="tickets")
    
    