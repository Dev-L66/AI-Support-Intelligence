from unittest.mock import MagicMock, patch
from pydantic import ValidationError
import pytest
from backend.services.ticket_classifier import classify_ticket
from backend.config.groq_config import groq_client

def test_ticket_classifier():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"category":"technical_problem"}'
    with patch("backend.services.ticket_classifier.groq_client.chat.completions.create") as mock_create:
         mock_create.return_value = mock_response
         result = classify_ticket("Laptop won't turn on","My laptop does not start even after charging.")
    assert result.category.value == "technical_problem"
    mock_create.assert_called_once()

def test_ticket_classifier_empty_response():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = ''
    with patch("backend.services.ticket_classifier.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValueError):
                  classify_ticket("Laptop won't turn on","My laptop does not start even after charging.")

def test_ticket_classifier_invalid_category():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"category":"teroblem"}'
    with patch("backend.services.ticket_classifier.groq_client.chat.completions.create") as mock_create:
             mock_create.return_value = mock_response      
             with pytest.raises(ValidationError):
                  classify_ticket("Laptop won't turn on","My laptop does not start even after charging.")