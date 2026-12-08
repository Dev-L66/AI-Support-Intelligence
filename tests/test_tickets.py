from backend.models.tickets_model import Ticket
from backend.models.users_model import User
from backend.utils.jwt_util import create_access_token
from backend.core.security import hash_password

def test_create_ticket(authenticated_client, db_session):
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


def test_get_ticket(authenticated_client, db_session):
    response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "xyz@gmail.com"
    })
    
    assert response.status_code == 200

    created_ticket_data = response.json()

    get_response = authenticated_client.get(f"/tickets/{created_ticket_data['id']}")

    assert get_response.status_code == 200

    ticket_data = get_response.json()

    ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()
    assert ticket is not None
    assert ticket_data["id"] == created_ticket_data["id"]
    assert ticket_data["subject"] == "Laptop's broken."


# test for ticket not found
    
def test_ticket_not_found(authenticated_client):
    response = authenticated_client.get("/tickets/99999")

    assert response.status_code == 404


def test_update_ticket(authenticated_client, db_session):
    response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "xyz@gmail.com"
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


def test_get_tickets(authenticated_client):

    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200

    created_ticket_data = create_response.json()

    get_response = authenticated_client.get("/tickets")

    assert get_response.status_code == 200

    tickets_data = get_response.json()

    assert isinstance(tickets_data, list)
    assert len(tickets_data) > 0

    assert any(
    created_ticket_data["id"] == ticket["id"]
    for ticket in tickets_data
)
    
def test_get_tickets_pagination(authenticated_client):

    create_response1 = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })

    create_response2 = authenticated_client.post("/tickets", json= {
                            "subject": "Phone's broken.",
                            "description": "Screen not working.",
                            "customer_email": "abc@gmail.com"
                    })

    create_response3 = authenticated_client.post("/tickets", json= {
                                "subject": "Ipad broken.",
                                "description": "Touch not working.",
                                "customer_email": "pqr@gmail.com"
                        })

    assert create_response1.status_code == 200
    assert create_response2.status_code == 200
    assert create_response3.status_code == 200
   
    get_response_limit = authenticated_client.get("/tickets?limit=2")

    assert get_response_limit.status_code == 200

    tickets_data = get_response_limit.json()

    assert len(tickets_data) == 2

    get_response_skip = authenticated_client.get("/tickets?skip=1&limit=2")

    assert get_response_skip.status_code == 200

    tickets_data = get_response_skip.json()
  

    assert create_response1.json()['id'] != tickets_data[0]["id"]
    assert create_response2.json()["id"] == tickets_data[0]["id"]
    assert create_response3.json()['id'] == tickets_data[1]["id"]


def test_get_tickets_invalid_skip(authenticated_client):

    response = authenticated_client.get("/tickets?skip=-1")
    assert response.status_code == 422


def test_get_tickets_zero_limit(authenticated_client):

    response = authenticated_client.get("/tickets?limit=0")
    assert response.status_code == 422


def test_get_tickets_excessive_limit(authenticated_client):
    response = authenticated_client.get("/tickets?limit=101")
    assert response.status_code == 422

def test_get_tickets_negative_limit(authenticated_client):
    response = authenticated_client.get("/tickets?limit=-1")
    assert response.status_code == 422

def test_get_tickets_empty(authenticated_client):
    response = authenticated_client.get("/tickets")
    assert response.status_code == 200
    get_response = response.json()
    assert get_response == []
    

def test_update_ticket_invalid_status(authenticated_client, db_session):
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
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
                    "customer_email": "xyz@gmail.com"
            })
      assert create_response.status_code == 200
    
      create_response_json = create_response.json()
    
      empty_response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={})
    
      assert empty_response.status_code == 400

def test_update_ticket_not_found(authenticated_client):
    response = authenticated_client.patch(f"/tickets/9999",  json={"status": "resolved"})
    assert response.status_code == 404

def test_update_ticket_null_value(authenticated_client):
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()
        
    null_response = authenticated_client.patch(f"/tickets/{create_response_json['id']}", json={"status":None})
        
    assert null_response.status_code == 422

def test_update_multiple_fields(authenticated_client, db_session):
    create_response = authenticated_client.post("/tickets", json={
                            "subject": "Laptop's broken.",
                            "description": "Motherboard not working.",
                            "customer_email": "xyz@gmail.com"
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
    
def test_delete_ticket(authenticated_client, db_session):
    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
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


def test_customer_can_only_see_own_tickets(authenticated_client, db_session):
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
        user_id = user1.id,
        subject = "Laptop screen broken.",
        customer_email = "devl0@yahoo.com",
        description = "Laptop screen broken.",
        status = "open"

    )

    ticket2 = Ticket(
            user_id = user2.id,
            subject = "Laptop dead.",
            customer_email = "abc@yahoo.com",
            description = "Laptop not working.",
            status = "open"
    
        )

    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)

    access_token = create_access_token(user1.id)

    authenticated_client.headers.update({
    "Authorization": f"Bearer {access_token}"
})

    response = authenticated_client.get("/tickets")

    assert response.status_code == 200


