from sqlalchemy import func 
from backend.models.tickets_model import Ticket
from backend.models.agentprofile_model import AgentProfile
from sqlalchemy.orm import Session

def get_active_workload(db: Session, agent_id: int) -> int:
    active_workload = db.query(func.count(Ticket.id)).filter(Ticket.assigned_to == agent_id, Ticket.status.in_(["open", "in_progress"])).scalar()

    return active_workload

def get_total_assignments(db:Session, agent_id:int) -> int:
    total_assignments = db.query(func.count(Ticket.id)).filter(Ticket.assigned_to == agent_id).scalar()

    return total_assignments

def get_available_agents(db:Session):
    available_agents = db.query(AgentProfile).filter(AgentProfile.is_available).all()

    return available_agents

def get_agents_by_specialization(db:Session, category: str):
    