from backend.models.users_model import User
from backend.models.tickets_model import Ticket
from backend.core.security import hash_password
from backend.utils.jwt_util import create_access_token




def test_customer_create_ticket(authenticated_client, db_session):

    user1 = User (email = "xyz@gmail.com",
                            hashed_password = hash_password("hello123"),
                            is_verified = True,
                            role="customer")
    
                                 
    db_session.add(user1)
    db_session.commit()
    db_session.refresh(user1) 

    access_token = create_access_token(user1.id)
             
    authenticated_client.headers.update({
                 "Authorization": f"Bearer {access_token}"
             })
         
    response = authenticated_client.post("/tickets", json={
        "subject": "Laptop's broken.",
        "description": "Motherboard not working.",
        "customer_email": "xyz@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()

    assert saved_ticket is not None

    assert saved_ticket.subject == "Laptop's broken."

    assert saved_ticket.user_id == user1.id

def test_create_ticket_invalid_email(authenticated_client, db_session):

    ticket_count = db_session.query(Ticket).count()

    response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "abcde"
        })

    assert response.status_code == 422

    ticket_after = db_session.query(Ticket).count()

    assert ticket_count == ticket_after

def test_customer_cannot_create_ticket_for_another_user(authenticated_client, db_session):

     user1 = User (email = "xyz@yahoo.com",
                        hashed_password = hash_password("hello123"),
                        is_verified = True,
                        role="customer")
     user2 = User (email = "abc@yahoo.com",
                             hashed_password = hash_password("hello123"),
                             is_verified = True,
                             role="customer")
     
                         
     db_session.add_all([user1, user2])
     db_session.commit()
     db_session.refresh(user1) 
     db_session.refresh(user2)

     
     access_token = create_access_token(user1.id)
     
     authenticated_client.headers.update({
         "Authorization": f"Bearer {access_token}"
     })
     
     response = authenticated_client.post("/tickets",json={"user_id" : user2.id,
                          "subject" : "Laptop screen broken.",
                          "customer_email": "xyz@yahoo.com",
                          "description" : "Laptop screen broken.",
                          "status" : "open"} )

     created_ticket = response.json()

     assert response.status_code == 200
     assert created_ticket["user_id"] == user1.id
     assert created_ticket["user_id"] != user2.id

def test_admin_create_ticket(authenticated_client, db_session):

    user1 = User (email = "xyz@gmail.com",
                            hashed_password = hash_password("hello123"),
                            is_verified = True,
                            role="admin")
    
                                 
    db_session.add(user1)
    db_session.commit()
    db_session.refresh(user1) 

    access_token = create_access_token(user1.id)
             
    authenticated_client.headers.update({
                 "Authorization": f"Bearer {access_token}"
             })
         
    response = authenticated_client.post("/tickets", json={
        "subject": "Laptop's broken.",
        "description": "Motherboard not working.",
        "customer_email": "xyz@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()

    assert saved_ticket is not None

    assert saved_ticket.subject == "Laptop's broken."

    assert ticket_data["user_id"] == user1.id

    assert saved_ticket.user_id == user1.id

def test_agent_create_ticket(authenticated_client, db_session):
    
    user1 = User (email = "xyz@gmail.com",
                            hashed_password = hash_password("hello123"),
                            is_verified = True,
                            role="agent")
    
                                 
    db_session.add(user1)
    db_session.commit()
    db_session.refresh(user1) 

    access_token = create_access_token(user1.id)
             
    authenticated_client.headers.update({
                 "Authorization": f"Bearer {access_token}"
             })
         
    response = authenticated_client.post("/tickets", json={
        "subject": "Laptop's broken.",
        "description": "Motherboard not working.",
        "customer_email": "xyz@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()

    assert saved_ticket is not None

    assert saved_ticket.subject == "Laptop's broken."

    assert ticket_data["user_id"] == user1.id

    assert saved_ticket.user_id == user1.id