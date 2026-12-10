from unittest.mock import MagicMock
import pytest
from backend.services.ticket_classifier import classify_ticket

def test_ticket_classifier():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = {""}
