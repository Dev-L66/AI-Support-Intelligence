from unittest.mock import MagicMock, patch
from pydantic import ValidationError
import pytest
from backend.services.agent_assignment import assign_ticket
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