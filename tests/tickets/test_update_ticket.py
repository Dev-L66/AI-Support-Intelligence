from backend.models.tickets_model import Ticket
from backend.models.users_model import User
from backend.utils.jwt_util import create_access_token
from backend.core.security import hash_password

def test_admin_can_update_ticket(authenticated_client, db_session):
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
            "customer_email": "sdkd@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    patch_response = authenticated_client.patch(f"/tickets/{ticket_data['id']}", json={"status": "resolved"})

    assert patch_response.status_code == 200
    
    updated_ticket_data = patch_response.json()

    assert updated_ticket_data["status"] == "resolved"
    
    update_ticket = db_session.query(Ticket).filter(Ticket.id == updated_ticket_data["id"] ).first()
    
    assert update_ticket is not None
    
    assert update_ticket.status == "resolved"

def test_agent_can_update_ticket(authenticated_client, db_session):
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
            "customer_email": "sdkd@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    patch_response = authenticated_client.patch(f"/tickets/{ticket_data['id']}", json={"status": "resolved"})

    assert patch_response.status_code == 200
    
    updated_ticket_data = patch_response.json()

    assert updated_ticket_data["status"] == "resolved"
    
    update_ticket = db_session.query(Ticket).filter(Ticket.id == updated_ticket_data["id"] ).first()
    
    assert update_ticket is not None
    
    assert update_ticket.status == "resolved"
   
def test_update_ticket_invalid_status(authenticated_client, db_session):
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "sdkd@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()

    ticket = db_session.query(Ticket).filter(Ticket.id == create_response_json["id"]).first()

    assert ticket is not None

    assert ticket.status == "open"

    response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={"status":"pending"})

    assert response.status_code == 422

def test_update_ticket_empty_payload(authenticated_client):
      create_response = authenticated_client.post("/tickets", json={
                    "subject": "Laptop's broken.",
                    "description": "Motherboard not working.",
                    "customer_email": "sdkd@gmail.com"
            })
      assert create_response.status_code == 200
    
      create_response_json = create_response.json()
    
      empty_response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={})
    
      assert empty_response.status_code == 400

def test_customer_update_ticket_not_found(authenticated_client):
    response = authenticated_client.patch(f"/tickets/9999",  json={"status": "resolved"})
    assert response.status_code == 404

def test_update_ticket_null_value(authenticated_client, db_session):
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
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "sdkd@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()
        
    null_response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={"status":None})
        
    assert null_response.status_code == 422

def test_update_multiple_fields(authenticated_client, db_session):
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
    create_response = authenticated_client.post("/tickets", json={
                            "subject": "Laptop's broken.",
                            "description": "Motherboard not working.",
                            "customer_email": "sdkd@gmail.com"
                    })
    assert create_response.status_code == 200
            
    create_response_json = create_response.json()
            
    multiple_response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={"subject": "Keyboard's broken.","status":"in_progress"})

    assert multiple_response.status_code == 200

    updated_ticket_data = multiple_response.json()
    assert updated_ticket_data["subject"] == "Keyboard's broken."
    assert updated_ticket_data["status"] == "in_progress"

    update_ticket = db_session.query(Ticket).filter(Ticket.id == updated_ticket_data["id"] ).first()
    assert update_ticket is not None
    assert update_ticket.subject == "Keyboard's broken."
    assert update_ticket.status == "in_progress"

def test_customer_cannot_update_another_customers_ticket(authenticated_client, db_session):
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
        
    response = authenticated_client.patch(f"/tickets/{ticket1.id}",json={"subject": "Mobile broken."} )
    
        
    assert response.status_code == 404

    db_session.refresh(ticket1)
    assert ticket1.subject == "Laptop screen broken."

def test_customer_can_update_own_ticket(authenticated_client, db_session):
      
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
        
    response = authenticated_client.patch(f"/tickets/{ticket.id}",json={"subject": "Mobile broken."} )
    
        
    assert response.status_code == 200

    assert ticket.subject == "Mobile broken."   

def test_agent_can_update_another_customers_ticket(authenticated_client, db_session):
    user1 = User (
                           email = "devl0@yahoo.com",
                           hashed_password = hash_password("hello123"),
                           is_verified = True,
                           role="agent"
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
        
    response = authenticated_client.patch(f"/tickets/{ticket1.id}",json={"subject": "Mobile broken."} )
    
        
    assert response.status_code == 200

    data = response.json()

    assert data["subject"] == "Mobile broken."
    db_session.refresh(ticket1)
    assert ticket1.subject == "Mobile broken."
    assert data["user_id"] == user2.id

def test_admin_can_update_another_customers_ticket(authenticated_client, db_session):
    user1 = User (
                           email = "devl0@yahoo.com",
                           hashed_password = hash_password("hello123"),
                           is_verified = True,
                           role="admin"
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
        
    response = authenticated_client.patch(f"/tickets/{ticket1.id}",json={"subject": "Mobile broken."} )
    
        
    assert response.status_code == 200

    data = response.json()

    assert data["subject"] == "Mobile broken."
    db_session.refresh(ticket1)
    assert ticket1.subject == "Mobile broken."

def test_admin_update_ticket_not_found(authenticated_client, db_session):

    user1 = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="admin"
                       )
            

                
    db_session.add(user1)
    db_session.commit()
    db_session.refresh(user1)
    
   
            
            
    access_token = create_access_token(user1.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
            
    response = authenticated_client.patch(f"/tickets/9999",  json={"status": "resolved"})
            
    assert response.status_code == 404

    data = response.json()
    
    assert data["detail"] == "Ticket not found."
    
def test_agent_update_ticket_not_found(authenticated_client, db_session):

    user1 = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="agent"
                       )
            

                
    db_session.add(user1)
    db_session.commit()
    db_session.refresh(user1)
    
   
            
            
    access_token = create_access_token(user1.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
            
    response = authenticated_client.patch(f"/tickets/9999",  json={"status": "resolved"})
            
    assert response.status_code == 404

    data = response.json()
    
    assert data["detail"] == "Ticket not found."
    


    

    