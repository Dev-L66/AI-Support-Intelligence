from unittest.mock import MagicMock, patch
from backend.services.agent_assignment import assign_ticket, select_best_agent
from backend.models.tickets_model import Ticket

def test_assign_ticket_without_category():
    db = MagicMock()

    ticket = Ticket(
        subject = "Laptop issue",
        customer_email = "test@example.com",
        description = "My laptop does not start.",
        category = None,
        assigned_to = None
    )

    result  = assign_ticket(db, ticket)

    assert result is None
    assert ticket.assigned_to is None
    db.commit.assert_not_called()

def test_assign_ticket_no_eligible_agents():
    db = MagicMock()

    ticket = Ticket(
            subject = "Laptop issue",
            customer_email = "test@example.com",
            description = "My laptop does not start.",
            category = "technical_problem",
            assigned_to = None
        )

    with patch("backend.services.agent_assignment.get_eligible_agents") as mock_get_agents:
        mock_get_agents.return_value = []      
        result = assign_ticket(db, ticket)

    assert result is None
    assert ticket.assigned_to is None
    db.commit.assert_not_called()
    mock_get_agents.assert_called_once_with(db, ticket.category)

def test_assign_ticket_successfully():
    db = MagicMock()   
    ticket = Ticket(
                subject = "Laptop issue",
                customer_email = "test@example.com",
                description = "My laptop does not start.",
                category = "technical_problem",
                assigned_to = None
            )
    agent = MagicMock()
    agent.user_id = 5
    
    with patch("backend.services.agent_assignment.get_eligible_agents") as mock_get_agents:
            mock_get_agents.return_value = [agent]      
            with patch("backend.services.agent_assignment.select_best_agent") as mock_select:
                        mock_select.return_value = agent 
                        result = assign_ticket(db, ticket)

    assert result is ticket
    assert ticket.assigned_to == 5   
    db.commit.assert_called_once() 
    db.refresh.assert_called_once_with(ticket) 

def test_assign_ticket_when_no_best_agent():
    db = MagicMock()

    ticket = Ticket(
                    subject = "Laptop issue",
                    customer_email = "test@example.com",
                    description = "My laptop does not start.",
                    category = "technical_problem",
                    assigned_to = None
                )

    with patch("backend.services.agent_assignment.get_eligible_agents") as mock_eligible:
            mock_eligible.return_value = [MagicMock(user_id=5)]

            with patch("backend.services.agent_assignment.select_best_agent") as mock_get_agents:
                mock_get_agents.return_value = None      
                result = assign_ticket(db, ticket)

    assert result is None
    assert ticket.assigned_to is None
    db.commit.assert_not_called()
    
def test_assign_ticket_already_assigned():
    db = MagicMock()
    
    ticket = Ticket(
                        subject = "Laptop issue",
                        customer_email = "test@example.com",
                        description = "My laptop does not start.",
                        category = "technical_problem",
                        assigned_to = 5
                    )
          
    result = assign_ticket(db, ticket)
    
    assert result is None
    assert ticket.assigned_to == 5
    db.commit.assert_not_called()  

def test_select_best_agent_with_empty_list():
    db = MagicMock()

    eligible_agents = []
  
    result = select_best_agent(db, eligible_agents)
      
    assert result is None
    assert eligible_agents == []
    db.commit.assert_not_called()
    