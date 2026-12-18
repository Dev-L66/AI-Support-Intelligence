from fastapi import APIRouter, HTTPException, Depends, Query
from backend.schemas.tickets_schema import CreateTicket, UpdateTicket, TicketResponse
from sqlalchemy.orm import Session
from backend.config.database import get_db
from backend.models.tickets_model import Ticket
from backend.models.users_model import User
from typing import List
from backend.utils.protected_routes import get_current_user
from backend.services.ticket_classifier import classify_ticket, TicketCategory
from backend.services.ticket_priority import classify_ticket_priority
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/tickets", response_model = TicketResponse)
def create_tickets(ticket: CreateTicket, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_ticket = Ticket(**ticket.model_dump(), user_id=current_user.id)

    if current_user.role == "customer" and new_ticket.customer_email != current_user.email:
       raise HTTPException(status_code=403,detail="Customers can only create tickets using their own email.")
    try:
       classification = classify_ticket(new_ticket.subject, new_ticket.description)
       new_ticket.category = classification.category.value
        
    except Exception:
        logger.exception("Ticket category classification failed.")

    try:
           classification_priority = classify_ticket_priority(new_ticket.subject, new_ticket.description)
           new_ticket.priority = classification_priority.priority.value
            
    except Exception:
            logger.exception("Ticket classification of priority failed.")
       
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    
    return new_ticket



@router.get("/tickets", response_model=List[TicketResponse])
def get_tickets(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100),category: TicketCategory | None = Query(None), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Ticket)

    if current_user.role == "customer":
        query = query.filter(Ticket.user_id == current_user.id)

    if category is not None:
        query = query.filter(Ticket.category == category.value)

    return query.order_by(Ticket.id).offset(skip).limit(limit).all()
    



@router.get("/tickets/{ticket_id}", response_model = TicketResponse)
def get_ticket(ticket_id: int, db:Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id)

    if current_user.role == "customer":
        ticket = ticket.filter(Ticket.user_id == current_user.id)

    ticket = ticket.first()
      
    if not ticket:
           raise HTTPException(status_code =404, detail="Ticket not found.")
    
    return ticket
   
       

     
@router.patch("/tickets/{ticket_id}", response_model = TicketResponse)
def update_ticket(ticket_id: int, payload: UpdateTicket, db: Session = Depends(get_db), current_user: User = Depends(get_current_user) ):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id)

    if current_user.role == "customer":
       ticket = ticket.filter(Ticket.user_id == current_user.id)

    ticket = ticket.first()

    if not ticket: 
        raise HTTPException(status_code = 404, detail = "Ticket not found.")
    

    updates = payload.model_dump(exclude_unset=True)

    if current_user.role == "customer" and "status" in updates:
       raise HTTPException(status_code = 403, detail = "You are not allowed to update the status of the ticket.")

    if not updates:
        raise HTTPException(status_code=400, detail="No details for update provided.")
    
    for key, value in updates.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{key} cannot be null.")
        setattr(ticket, key, value)

    db.commit()
    db.refresh(ticket)
    return ticket



@router.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, db:Session =Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id)

    if current_user.role == "agent":
        raise HTTPException(status_code=403,detail="Agents are not allowed to delete tickets.")

    if current_user.role == "customer":
        ticket = ticket.filter(Ticket.user_id == current_user.id)

    ticket = ticket.first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found.")

    db.delete(ticket)
    db.commit()
    return {"message": "Ticket deleted successfully."}


