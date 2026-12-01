from fastapi import APIRouter, FastAPI, HTTPException, Depends, Query
from backend.schemas.tickets_schema import CreateTicket, UpdateTicket, TicketResponse
from sqlalchemy.orm import Session
from backend.config.database import get_db
from backend.models.tickets_model import Ticket
from typing import List



app = FastAPI()

router = APIRouter()


@router.post("/tickets", response_model = TicketResponse)
def create_tickets(ticket: CreateTicket, db: Session = Depends(get_db)):
  
    new_ticket = Ticket(**ticket.model_dump())
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return new_ticket




@router.get("/tickets", response_model=List[TicketResponse])
def get_tickets(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    return db.query(Ticket).order_by(Ticket.id).offset(skip).limit(limit).all()
    



@router.get("/tickets/{ticket_id}", response_model = TicketResponse)
def get_ticket(ticket_id: int, db:Session = Depends(get_db)):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
      
    if not ticket:
           raise HTTPException(status_code =404, detail="Ticket not found.")
    return ticket
   
       

     
@router.patch("/tickets/{ticket_id}", response_model = TicketResponse)
def update_ticket(ticket_id: int, payload: UpdateTicket, db: Session = Depends(get_db) ):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket: 
        raise HTTPException(status_code = 404, detail = "Tickect not found.")

    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No details for update provided.")
    
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{key} cannot be null.")
        setattr(ticket, key, value)

    db.commit()
    db.refresh(ticket)
    return ticket



@router.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, db:Session =Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found.")

    db.delete(ticket)
    db.commit()
    return {"message": "Ticket deleted successfully."}


