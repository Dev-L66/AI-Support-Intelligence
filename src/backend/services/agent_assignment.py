from sqlalchemy import func 
from backend.models.tickets_model import Ticket
from backend.models.agentprofile_model import AgentProfile, AgentSpecialization
from sqlalchemy.orm import Session
from fastapi import Depends
from backend.config.database import get_db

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
    matching_agents = db.query(AgentProfile).join(AgentSpecialization).filter(AgentSpecialization.category == category, AgentProfile.is_available == True).all()
    return matching_agents

def has_capacity(db:Session, agent_profile:AgentProfile) -> bool:
    active_workload = get_active_workload(db, agent_profile.user_id)
    return active_workload < agent_profile.max_tickets

def get_eligible_agents(db:Session, category:str):
    matching_agents = get_agents_by_specialization(db, category)
    eligible_agents  = [agent for agent in matching_agents if has_capacity(db, agent)  ]
    return eligible_agents

def select_best_agent(db:Session, eligible_agents: list):
    if not eligible_agents:
        return None
    
    best_agent = min(eligible_agents, key=lambda agent:get_active_workload(db, agent.user_id))

    if best_agent is []:
        return

    
    