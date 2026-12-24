from sqlalchemy import Column, Integer, Boolean, ForeignKey
from backend.config.database import Base
from sqlalchemy.orm import relationship

class AgentProfile(Base):
    __tablename__ = "agent_profile"
    id =  Column(Integer, primary_key=True, autoincrement=True) 
    user_id  = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    is_available = Column(Boolean, default=True) 
    max_tickets = Column(Integer, default=10)

user = relationship("User", back_populates="agent_profile")