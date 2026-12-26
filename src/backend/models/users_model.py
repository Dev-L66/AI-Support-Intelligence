from sqlalchemy import Column, Integer, String, Boolean, CheckConstraint
from backend.config.database import Base
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False, unique=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="customer")
    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'agent', 'customer')",
            name="check_user_role"
        ),
    )
    is_verified = Column(Boolean, default=False, nullable=False)

    verification_tokens = relationship("EmailVerificationToken", back_populates = "user")
    tickets = relationship("Ticket", foreign_keys="Ticket.user_id", back_populates="user")
    agent_profile = relationship("AgentProfile", back_populates="user", uselist=False)
    assigned_tickets = relationship("Ticket", foreign_keys = "Ticket.assigned_to", back_populates="assigned_agent")