from backend.models.tickets_model import Ticket
from backend.models.users_model import User
from backend.utils.jwt_util import create_access_token
from backend.core.security import hash_password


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

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == ticket1.id
    assert data[0]["user_id"] == user1.id

def test_customer_cannot_access_another_customers_ticket(authenticated_client, db_session):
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
    
    response = authenticated_client.get(f"/tickets/{ticket1.id}")

    print(response)
    
    assert response.status_code == 404
    
def test_agent_can_view_all_tickets(authenticated_client,db_session):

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
    user3 = User (
                                   email = "hello@yahoo.com",
                                   hashed_password = hash_password("hello123"),
                                   is_verified = True,
                                   role="agent"
                           )
                
    db_session.add_all([user1, user2, user3])
    db_session.commit()
    db_session.refresh(user1)
    db_session.refresh(user2)
    db_session.refresh(user3)
    
    ticket1 = Ticket(
                    user_id = user2.id,
                    subject = "Laptop screen broken.",
                    customer_email="abc@yahoo.com",
                    description = "Laptop screen broken.",
                    status = "open"
            
                )
    ticket2 = Ticket(
                        user_id = user1.id,
                        subject = "Mobile screen broken.",
                        customer_email="devl0@yahoo.com",
                        description = "Mobile screen broken.",
                        status = "open"
                
                    )
            
            
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
            
            
    access_token = create_access_token(user3.id)
    authenticated_client.headers.update({
                "Authorization": f"Bearer {access_token}"
            })
    response = authenticated_client.get(f"/tickets" )
        
            
    assert response.status_code == 200
    data = response.json()

    assert len(data) == 2
    assert data[0]["id"] == ticket1.id
    assert data[1]["id"] == ticket2.id  

def test_agent_can_access_another_customers_tickets(authenticated_client,db_session):
            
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
    response = authenticated_client.get(f"/tickets/{ticket1.id}" )
        
            
    assert response.status_code == 200
    data = response.json()
    assert ticket1.id == data["id"]

def test_admin_can_view_all_tickets(authenticated_client,db_session):
    user1 = User (
                                           email = "abc@yahoo.com",
                                           hashed_password = hash_password("hello123"),
                                           is_verified = True,
                                           role="customer"
                                   )
    user2 = User (
                                               email = "xyz@yahoo.com",
                                               hashed_password = hash_password("hello123"),
                                               is_verified = True,
                                               role="customer"
                                       )
    user3 = User (
                                           email = "pqr@yahoo.com",
                                           hashed_password = hash_password("hello123"),
                                           is_verified = True,
                                           role="admin"
                                   )
    db_session.add_all([user1, user2, user3])
    db_session.commit()
    db_session.refresh(user1)
    db_session.refresh(user2)
    db_session.refresh(user3)
    
    ticket1 = Ticket(
                            user_id = user1.id,
                            subject = "Laptop screen broken.",
                            customer_email="abc@yahoo.com",
                            description = "Laptop screen broken.",
                            status = "open"
                    
                        )
    ticket2 = Ticket(
                                user_id = user2.id,
                                subject = "Laptop screen broken.",
                                customer_email="abc@yahoo.com",
                                description = "Laptop screen broken.",
                                status = "open"
                        
                            )
    
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
                    
                    
    access_token = create_access_token(user3.id)
    authenticated_client.headers.update({
                        "Authorization": f"Bearer {access_token}"
                    })
    response = authenticated_client.get(f"/tickets")
                
    data = response.json()              
    assert response.status_code == 200
    assert len(data) == 2
    ticket_ids = [item["id"] for item in data]
    assert ticket1.id in ticket_ids
    assert ticket2.id in ticket_ids
           
def test_admin_can_access_another_customers_ticket(authenticated_client, db_session):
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
    response = authenticated_client.get(f"/tickets/{ticket1.id}" )
            
                
    assert response.status_code == 200
    data = response.json()
    assert ticket1.id == data["id"]

def test_customer_create_ticket_with_another_users_email(authenticated_client, db_session):
    user1 = User (email = "xyz@gmail.com",
                                hashed_password = hash_password("hello123"),
                                is_verified = True,
                                role="customer")

    user2 = User (email = "abc@gmail.com",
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
             
    response = authenticated_client.post("/tickets", json={
            "subject": "Laptop's broken.",
            "description": "Motherboard not working.",
            "customer_email": "abc@gmail.com"
        })
    data = response.json()
    assert response.status_code == 403
    assert data["detail"] == "Customers can only create tickets using their own email."
    assert db_session.query(Ticket).count() == 0
    
def test_customer_cannot_access_another_customers_ticket_using_filter(authenticated_client, db_session):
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
            customer_email="abc@yahoo.com",
            description = "Laptop screen broken.",
            status = "open",
            category = "technical_problem"
    
        )

    ticket2 = Ticket(
                user_id = user2.id,
                subject = "Laptop screen broken.",
                customer_email="devl0@yahoo.com",
                description = "Laptop screen broken.",
                status = "open",
                category = "technical_problem"
        
            )
    
    
    db_session.add_all([ticket1, ticket2])
    db_session.commit()
    db_session.refresh(ticket1)
    db_session.refresh(ticket2)
    
    
    access_token = create_access_token(user1.id)
    
    authenticated_client.headers.update({
        "Authorization": f"Bearer {access_token}"
    })
    
    response = authenticated_client.get(f"/tickets?category=technical_problem")

    
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["user_id"] == user1.id
    