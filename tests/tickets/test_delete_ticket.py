from backend.models.tickets_model import Ticket
from backend.models.users_model import User
from backend.utils.jwt_util import create_access_token
from backend.core.security import hash_password


def test_delete_ticket(authenticated_client, db_session):
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "sdkd@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()
        
    delete_response = authenticated_client.delete(f"/tickets/{create_response_json['id']}")
    
    assert delete_response.status_code == 200

    ticket = db_session.query(Ticket).filter(Ticket.id == create_response_json["id"]).first()

    assert ticket is None 

def test_delete_ticket_not_found(authenticated_client):
     delete_response = authenticated_client.delete(f"/tickets/99999")
     assert delete_response.status_code == 404

def test_customer_cannot_delete_another_customers_ticket(authenticated_client, db_session):
    user1 = User (
                           email = "devl0@yahoo.com",
                           hashed_password = hash_password("hello123"),
                           is_verified = True,
                           role="customer"
                   )
        
    user2 = User (
                               email = "abc@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="customer"
                       )
            
    db_session.add_all([user1, user2])
    db_session.commit()
    db_session.refresh(user1)
    db_session.refresh(user2)
        
    ticket1 = Ticket(
                user_id = user2.id,
                subject = "Laptop screen broken.",
                customer_email="abc@yahoo.com",
                description = "Laptop screen broken.",
                status = "open"
        
            )
        
        
    db_session.add(ticket1)
    db_session.commit()
    db_session.refresh(ticket1)
        
        
    access_token = create_access_token(user1.id)
    authenticated_client.headers.update({
            "Authorization": f"Bearer {access_token}"
        })
        
    response = authenticated_client.delete(f"/tickets/{ticket1.id}")
        
    assert response.status_code == 404
    db_session.refresh(ticket1)
    assert ticket1.id is not None
    assert ticket1.user_id == user2.id
  
def test_customer_can_delete_own_ticket(authenticated_client, db_session):     
    user = User (
                               email = "abc@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="customer"
                       )
            
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

        
    ticket = Ticket(
                user_id = user.id,
                subject = "Laptop screen broken.",
                customer_email="abc@yahoo.com",
                description = "Laptop screen broken.",
                status = "open"
        
            )
        
        
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
        
        
    access_token = create_access_token(user.id)
    authenticated_client.headers.update({
            "Authorization": f"Bearer {access_token}"
        })
        
    response = authenticated_client.delete(f"/tickets/{ticket.id}")
        
    assert response.status_code == 200

    deleted_ticket = db_session.query(Ticket).filter(Ticket.id == ticket.id).first()

    assert deleted_ticket is None

def test_agent_cannot_delete_tickets(authenticated_client,db_session):

    user1 = User (
                                       email = "abc@yahoo.com",
                                       hashed_password = hash_password("hello123"),
                                       is_verified = True,
                                       role="customer"
                               )
    user2 = User (
                                       email = "hello@yahoo.com",
                                       hashed_password = hash_password("hello123"),
                                       is_verified = True,
                                       role="agent"
                               )
                    
    db_session.add_all([user1, user2])
    db_session.commit()
    db_session.refresh(user1)
    db_session.refresh(user2)
    
    ticket1 = Ticket(
                        user_id = user1.id,
                        subject = "Laptop screen broken.",
                        customer_email="abc@yahoo.com",
                        description = "Laptop screen broken.",
                        status = "open"
                
                    )
                
                
    db_session.add(ticket1)
    db_session.commit()
    db_session.refresh(ticket1)
                
                
    access_token = create_access_token(user2.id)
    authenticated_client.headers.update({
                    "Authorization": f"Bearer {access_token}"
                })
    response = authenticated_client.delete(f"/tickets/{ticket1.id}")
            
                
    assert response.status_code == 403
    
    assert db_session.query(Ticket).filter(Ticket.id == ticket1.id).first() is not None

def test_admin_can_delete_another_customers_tickets(authenticated_client,db_session):

    user1 = User (
                                       email = "abc@yahoo.com",
                                       hashed_password = hash_password("hello123"),
                                       is_verified = True,
                                       role="customer"
                               )
    user2 = User (
                                       email = "hello@yahoo.com",
                                       hashed_password = hash_password("hello123"),
                                       is_verified = True,
                                       role="admin"
                               )
                    
    db_session.add_all([user1, user2])
    db_session.commit()
    db_session.refresh(user1)
    db_session.refresh(user2)
    
    ticket1 = Ticket(
                        user_id = user1.id,
                        subject = "Laptop screen broken.",
                        customer_email="abc@yahoo.com",
                        description = "Laptop screen broken.",
                        status = "open"
                
                    )
                
                
    db_session.add(ticket1)
    db_session.commit()
    db_session.refresh(ticket1)
                
                
    access_token = create_access_token(user2.id)
    authenticated_client.headers.update({
                    "Authorization": f"Bearer {access_token}"
                })
    response = authenticated_client.delete(f"/tickets/{ticket1.id}")
            
                
    assert response.status_code == 200
    
    assert db_session.query(Ticket).filter(Ticket.id == ticket1.id).first() is None

