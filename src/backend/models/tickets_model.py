from sqlalchemy import Column, Integer, String, Text
from backend.config.database import Base


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    subject = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=False) 
    description = Column(Text, nullable=False)
    status = Column(String(20), default="open", nullable=False)