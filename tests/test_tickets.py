from backend.models.tickets_model import Ticket

def test_create_ticket(client, db_session):
    response = client.post("/tickets", json={
        "subject": "Laptop's broken.",
        "description": "Motherboard not working.",
        "customer_email": "xyz@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    saved_ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()

    assert saved_ticket is not None

    assert saved_ticket.subject == "Laptop's broken."


def test_create_ticket_invalid_email(client, db_session):

    ticket_count = db_session.query(Ticket).count()

    response = client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "abcde"
        })

    assert response.status_code == 422

    ticket_after = db_session.query(Ticket).count()

    assert ticket_count == ticket_after




def test_get_ticket(client, db_session):
    response = client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "xyz@gmail.com"
    })
    
    assert response.status_code == 200

    created_ticket_data = response.json()

    get_response = client.get(f"/tickets/{created_ticket_data['id']}")

    assert get_response.status_code == 200

    ticket_data = get_response.json()

    ticket = db_session.query(Ticket).filter(Ticket.id == ticket_data["id"]).first()
    assert ticket is not None
    assert ticket_data["id"] == created_ticket_data["id"]
    assert ticket_data["subject"] == "Laptop's broken."


# test for ticket not found
    
def test_ticket_not_found(client):
    response = client.get("/tickets/99999")

    assert response.status_code == 404



def test_update_ticket(client, db_session):
    response = client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "xyz@gmail.com"
    })

    assert response.status_code == 200

    ticket_data = response.json()

    patch_response = client.patch(f"/tickets/{ticket_data['id']}", json={"status": "resolved"})

    assert patch_response.status_code == 200
    
    updated_ticket_data = patch_response.json()

    assert updated_ticket_data["status"] == "resolved"
    
    update_ticket = db_session.query(Ticket).filter(Ticket.id == updated_ticket_data["id"] ).first()
    
    assert update_ticket is not None
    
    assert update_ticket.status == "resolved"


def test_get_tickets(client):

    create_response = client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200

    created_ticket_data = create_response.json()

    get_response = client.get("/tickets")

    assert get_response.status_code == 200

    tickets_data = get_response.json()

    assert isinstance(tickets_data, list)
    assert len(tickets_data) > 0

    assert any(
    created_ticket_data["id"] == ticket["id"]
    for ticket in tickets_data
)
    
def test_get_tickets_pagination(client):

    create_response1 = client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })

    create_response2 = client.post("/tickets", json= {
                            "subject": "Phone's broken.",
                            "description": "Screen not working.",
                            "customer_email": "abc@gmail.com"
                    })

    create_response3 = client.post("/tickets", json= {
                                "subject": "Ipad broken.",
                                "description": "Touch not working.",
                                "customer_email": "pqr@gmail.com"
                        })

    assert create_response1.status_code == 200
    assert create_response2.status_code == 200
    assert create_response3.status_code == 200
   
    get_response_limit = client.get("/tickets?limit=2")

    assert get_response_limit.status_code == 200

    tickets_data = get_response_limit.json()

    assert len(tickets_data) == 2

    get_response_skip = client.get("/tickets?skip=1&limit=2")

    assert get_response_skip.status_code == 200

    tickets_data = get_response_skip.json()
  

    assert create_response1.json()['id'] != tickets_data[0]["id"]
    assert create_response2.json()["id"] == tickets_data[0]["id"]
    assert create_response3.json()['id'] == tickets_data[1]["id"]



def test_get_tickets_invalid_skip(client):

    response = client.get("/tickets?skip=-1")
    assert response.status_code == 422


def test_get_tickets_zero_limit(client):

    response = client.get("/tickets?limit=0")
    assert response.status_code == 422


def test_get_tickets_excessive_limit(client):
    response = client.get("/tickets?limit=101")
    assert response.status_code == 422

def test_get_tickets_negative_limit(client):
    response = client.get("/tickets?limit=-1")
    assert response.status_code == 422

def test_get_tickets_empty(client):
    response = client.get("/tickets")
    assert response.status_code == 200
    get_response = response.json()
    assert get_response == []

    

def test_update_ticket_invalid_status(client, db_session):
    create_response = client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()

    ticket = db_session.query(Ticket).filter(Ticket.id == create_response_json["id"]).first()

    assert ticket is not None

    assert ticket.status == "open"

    response = client.patch(f"/tickets/{create_response_json['id']}", json={"status":"pending"})

    assert response.status_code == 422


def test_update_ticket_empty_payload(client):
      create_response = client.post("/tickets", json={
                    "subject": "Laptop's broken.",
                    "description": "Motherboard not working.",
                    "customer_email": "xyz@gmail.com"
            })
      assert create_response.status_code == 200
    
      create_response_json = create_response.json()
    
      empty_response = client.patch(f"/tickets/{create_response_json['id']}", json={})
    
      assert empty_response.status_code == 400

def test_update_ticket_not_found(client):
    response = client.patch(f"/tickets/9999",  json={"status": "resolved"})
    assert response.status_code == 404

def test_update_ticket_null_value(client):
    create_response = client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()
        
    null_response = client.patch(f"/tickets/{create_response_json['id']}", json={"status":None})
        
    assert null_response.status_code == 422

def test_update_multiple_fields(client, db_session):
    create_response = client.post("/tickets", json={
                            "subject": "Laptop's broken.",
                            "description": "Motherboard not working.",
                            "customer_email": "xyz@gmail.com"
                    })
    assert create_response.status_code == 200
            
    create_response_json = create_response.json()
            
    multiple_response = client.patch(f"/tickets/{create_response_json['id']}", json={"subject": "Keyboard's broken.","status":"in_progress"})

    assert multiple_response.status_code == 200

    updated_ticket_data = multiple_response.json()
    assert updated_ticket_data["subject"] == "Keyboard's broken."
    assert updated_ticket_data["status"] == "in_progress"

    update_ticket = db_session.query(Ticket).filter(Ticket.id == updated_ticket_data["id"] ).first()
    assert update_ticket is not None
    assert update_ticket.subject == "Keyboard's broken."
    assert update_ticket.status == "in_progress"
    
def test_delete_ticket(client, db_session):
    create_response = client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "xyz@gmail.com"
                })
    assert create_response.status_code == 200
        
    create_response_json = create_response.json()
        
    delete_response = client.delete(f"/tickets/{create_response_json['id']}")
    
    assert delete_response.status_code == 200

    ticket = db_session.query(Ticket).filter(Ticket.id == create_response_json["id"]).first()

    assert ticket is None 

def test_delete_ticket_not_found(client):
     delete_response = client.delete(f"/tickets/99999")
     assert delete_response.status_code == 404
