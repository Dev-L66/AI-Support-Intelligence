from sqlalchemy import func 
from backend.models.tickets_model import Ticket
from backend.models.agentprofile_model import AgentProfile, AgentSpecialization
from sqlalchemy.orm import Session
import random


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
    
    workloads = [get_active_workload(db, agent.user_id) for agent in eligible_agents]

    lowest_workload = min(workloads)

    tied_agents = [agent for agent in eligible_agents if get_active_workload(db, agent.user_id) == lowest_workload]

    lowest_total = min(get_total_assignments(db, agent.user_id) for agent in tied_agents)
    finalists= [agent for agent in tied_agents if get_total_assignments(db,  agent.user_id) == lowest_total]

    best_agent = random.choice(finalists)

    return best_agent

def assign_ticket(db:Session, ticket:Ticket):
    if ticket.assigned_to is not None:
        return None
    
    if not ticket.category:
        return None

    eligible_agents = get_eligible_agents(db, ticket.category)

    best_agent = select_best_agent(db, eligible_agents)

    if best_agent is None:
        return None
    
    ticket.assigned_to = best_agent.user_id

    db.commit()
    db.refresh(ticket)

    return ticket
    