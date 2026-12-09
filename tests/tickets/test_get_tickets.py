from backend.models.tickets_model import Ticket


def test_get_ticket(authenticated_client, db_session):
    response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "sdkd@gmail.com"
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

def test_ticket_not_found(authenticated_client):
    response = authenticated_client.get("/tickets/99999")

    assert response.status_code == 404

def test_get_tickets(authenticated_client):

    create_response = authenticated_client.post("/tickets", json={
                        "subject": "Laptop's broken.",
                        "description": "Motherboard not working.",
                        "customer_email": "sdkd@gmail.com"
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
                        "customer_email": "sdkd@gmail.com"
                })

    create_response2 = authenticated_client.post("/tickets", json= {
                            "subject": "Phone's broken.",
                            "description": "Screen not working.",
                            "customer_email": "sdkd@gmail.com"
                    })

    create_response3 = authenticated_client.post("/tickets", json= {
                                "subject": "Ipad broken.",
                                "description": "Touch not working.",
                                "customer_email": "sdkd@gmail.com"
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
    
