from unittest.mock import MagicMock, patch
from pydantic import ValidationError
import pytest
from backend.services.ticket_priority import classify_ticket_priority


def test_ticket_priority_classification():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"priority":"high"}'
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             result = classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
             assert result.priority.value == "high"
             mock_create.assert_called_once()

def test_ticket_priority_classification_empty_response():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = ''
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValueError):
                  classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
                  mock_create.assert_called_once()

def test_ticket_priority_classification_inavlid_priority():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"priority": "critical"}'
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValidationError):
                  classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
                  mock_create.assert_called_once()

def test_ticket_priority_classification_missing_priority():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{}'
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValueError):
                  classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
                  mock_create.assert_called_once()

def test_ticket_priority_classification_missing_priority_value():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"priority": }'
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValueError):
                  classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
                  mock_create.assert_called_once()

def test_ticket_priority_classification_missing_priority_value():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"priority":""}'
    with patch("backend.services.ticket_priority.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValueError):
                  classify_ticket_priority("Laptop won't turn on","My laptop does not start even after charging.")
                  mock_create.assert_called_once()