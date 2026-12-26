from sqlalchemy import Column, Integer, Boolean, String, ForeignKey, UniqueConstraint
from backend.config.database import Base
from sqlalchemy.orm import relationship

class AgentProfile(Base):
    __tablename__ = "agent_profile"
    id =  Column(Integer, primary_key=True, autoincrement=True) 
    user_id  = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    is_available = Column(Boolean, default=True, nullable=False) 
    max_tickets = Column(Integer, default=10, nullable=False)

    user = relationship("User", back_populates="agent_profile")
    specializations = relationship("AgentSpecialization", back_populates="agent_profile")


class AgentSpecialization(Base):
    __tablename__ = "agent_specialization"
    id =  Column(Integer, primary_key=True, autoincrement=True)
    agent_profile_id = Column(Integer, ForeignKey("agent_profile.id"), nullable=False)
    category = Column(String(30), nullable=False)

    agent_profile = relationship("AgentProfile", back_populates="specializations")

    __table_args__ = (
        UniqueConstraint(
            "agent_profile_id",
            "category",
            name="uq_agent_category"
        ),
    )