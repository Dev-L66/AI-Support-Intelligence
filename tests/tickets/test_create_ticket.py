from backend.models.users_model import User
from backend.models.tickets_model import Ticket
from backend.core.security import hash_password
from backend.utils.jwt_util import create_access_token
from backend.services.ticket_classifier import TicketCategory,  TicketClassificationResult
from backend.services.ticket_priority import TicketPriorityResult, TicketPriority
from unittest.mock import patch
import pytest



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

    mock_result1 = TicketClassificationResult(category= TicketCategory.TECHNICAL_PROBLEM)
   
    mock_result2 = TicketPriorityResult(priority= TicketPriority.HIGH)
   
    with patch("backend.routes.tickets.classify_ticket", return_value = mock_result1) as mock_classifier:
        response = authenticated_client.post("/tickets", json={
        "subject": "Laptop's broken.",
        "description": "Motherboard not working.",
        "customer_email": "xyz@gmail.com"
    })
    
    with patch("backend.routes.tickets.classify_ticket_priority", return_value =  mock_result2) as mock_classifier_priority:
            response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "xyz@gmail.com"
        })

    assert response.status_code == 200

    ticket_data = response.json()

    assert ticket_data["category"] == "technical_problem"

    assert ticket_data["priority"] == "high"

    mock_classifier.assert_called_once()
    mock_classifier_priority.assert_called_once()

    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()

    assert saved_ticket is not None

    assert saved_ticket.subject == "Laptop's broken."

    assert saved_ticket.user_id == user1.id

    assert saved_ticket.category == "technical_problem"

    assert saved_ticket.priority == "high"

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

def test_create_ticket_filter_category(authenticated_client,db_session):

    user = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="customer"
                       )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    ticket1 = Ticket(
                    user_id = user.id,
                    subject = "Laptop screen broken.",
                    customer_email="devl0@yahoo.com",
                    description = "Laptop screen broken.",
                    status = "open",
                    category="technical_problem"
            
                )
    ticket2 = Ticket(
                        user_id = user.id,
                        subject = "Bill not getting paid.",
                        customer_email="devl0@yahoo.com",
                        description = "Bill pending.",
                        status = "open",
                        category="billing_issue"
                
                    )
            
            
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
            
            
    access_token = create_access_token(user.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
    response = authenticated_client.get(f"/tickets?category=technical_problem" )
        
            
    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1

    assert data[0]["category"] == "technical_problem" 
    assert data[0]["subject"] == "Laptop screen broken."

def test_create_ticket_with_no_filter_category(authenticated_client,db_session):

    user = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="customer"
                       )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    ticket1 = Ticket(
                    user_id = user.id,
                    subject = "Laptop screen broken.",
                    customer_email="devl0@yahoo.com",
                    description = "Laptop screen broken.",
                    status = "open",
                    category="technical_problem"
            
                )
    ticket2 = Ticket(
                        user_id = user.id,
                        subject = "Bill not getting paid.",
                        customer_email="devl0@yahoo.com",
                        description = "Bill pending.",
                        status = "open",
                        category="billing_issue"
                
                    )
            
            
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
            
            
    access_token = create_access_token(user.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
    response = authenticated_client.get(f"/tickets")
        
            
    assert response.status_code == 200
    data = response.json()

    assert len(data) == 2

    assert data[0]["category"] == "technical_problem" 
    assert data[1]["category"] == "billing_issue"
    assert data[0]["subject"] == "Laptop screen broken."
    assert data[1]["subject"] == "Bill not getting paid."

def test_create_ticket_with_invalid_filter_category(authenticated_client,db_session):

    user = User (
                               email = "devl0@yahoo.com",
                               hashed_password = hash_password("hello123"),
                               is_verified = True,
                               role="customer"
                       )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    ticket1 = Ticket(
                    user_id = user.id,
                    subject = "Laptop screen broken.",
                    customer_email="devl0@yahoo.com",
                    description = "Laptop screen broken.",
                    status = "open",
                    category="technical_problem"
            
                )
    ticket2 = Ticket(
                        user_id = user.id,
                        subject = "Bill not getting paid.",
                        customer_email="devl0@yahoo.com",
                        description = "Bill pending.",
                        status = "open",
                        category="billing_issue"
                
                    )
            
            
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
            
            
    access_token = create_access_token(user.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
    response = authenticated_client.get(f"/tickets?category=unknown_category")
        
            
    assert response.status_code == 422
    
def test_customer_create_ticket_when_category_classification_fails(authenticated_client, db_session):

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

    mock_result2 = TicketPriorityResult(priority= TicketPriority.HIGH)
       
    with patch("backend.routes.tickets.classify_ticket", side_effect=Exception("AI category classification failed.")) as mock_classifier_category:
            with patch("backend.routes.tickets.classify_ticket_priority", return_value =  mock_result2) as mock_classifier_priority:
                response = authenticated_client.post("/tickets", json={
                "subject": "Laptop's broken.",
                "description": "Motherboard not working.",
                "customer_email": "xyz@gmail.com"
            })
    
    assert response.status_code == 200
    
    ticket_data = response.json()
    
    assert ticket_data["category"] is None
    
    assert ticket_data["priority"] == "high"
    
    mock_classifier_category.assert_called_once()
    mock_classifier_priority.assert_called_once()
    
    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()
    
    assert saved_ticket is not None
    
    assert saved_ticket.subject == "Laptop's broken."
    
    assert saved_ticket.user_id == user1.id
    
    assert saved_ticket.category is None
    
    assert saved_ticket.priority == "high"
    
def test_customer_create_ticket_when_priority_classification_fails(authenticated_client, db_session):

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

    mock_result2 = TicketClassificationResult(category= TicketCategory.TECHNICAL_PROBLEM)
       
    with patch("backend.routes.tickets.classify_ticket_priority", side_effect=Exception("AI priority classification failed.")) as mock_classifier_priority:
            with patch("backend.routes.tickets.classify_ticket", return_value =  mock_result2) as mock_classifier_category:
                response = authenticated_client.post("/tickets", json={
                "subject": "Laptop's broken.",
                "description": "Motherboard not working.",
                "customer_email": "xyz@gmail.com"
            })
    
    assert response.status_code == 200
    
    ticket_data = response.json()
    
    assert ticket_data["category"] == "technical_problem"
    
    assert ticket_data["priority"] is None
    
    mock_classifier_category.assert_called_once()
    mock_classifier_priority.assert_called_once()
    
    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()
    
    assert saved_ticket is not None
    
    assert saved_ticket.subject == "Laptop's broken."
    
    assert saved_ticket.user_id == user1.id
    
    assert saved_ticket.category == "technical_problem"
    
    assert saved_ticket.priority is None
    
def test_customer_create_ticket_when_both_category_and_priority_classification_fails(authenticated_client, db_session):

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


    with patch("backend.routes.tickets.classify_ticket_priority", side_effect=Exception("AI category classification failed.")) as mock_classifier_category:
            with patch("backend.routes.tickets.classify_ticket", side_effect=Exception("AI priority classification failed.")) as mock_classifier_priority:
                    response = authenticated_client.post("/tickets", json={
                    "subject": "Laptop's broken.",
                    "description": "Motherboard not working.",
                    "customer_email": "xyz@gmail.com"
                })
    
    assert response.status_code == 200
    
    ticket_data = response.json()
    
    assert ticket_data["category"] is None
    
    assert ticket_data["priority"] is None
    
    mock_classifier_category.assert_called_once()
    mock_classifier_priority.assert_called_once()
    
    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()
    
    assert saved_ticket is not None
    
    assert saved_ticket.subject == "Laptop's broken."
    
    assert saved_ticket.user_id == user1.id
    
    assert saved_ticket.category is None
    
    assert saved_ticket.priority is None
    

     