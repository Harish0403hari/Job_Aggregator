import pytest
from ingestion.utils import clean_message, extract_metadata, validate_message
from ingestion.telegram_listener import TelegramListener
from ingestion.whatsapp_webhook import router
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

def test_clean_message():
    """Test message cleaning functionality"""
    # Test removing extra whitespace
    assert clean_message("  test   message  ") == "test message"
    
    # Test removing special characters
    assert clean_message("test@message!") == "test@message!"
    assert clean_message("test#$%^&*message") == "testmessage"

def test_extract_metadata():
    """Test metadata extraction"""
    message = "Contact us at test@example.com or call 123-456-7890"
    metadata = extract_metadata(message)
    
    assert metadata['has_contact'] == True
    assert metadata['has_phone'] == True
    assert metadata['word_count'] == 8
    assert metadata['character_count'] == len(message)

def test_validate_message():
    """Test message validation"""
    # Test short message
    assert validate_message("Too short") == False
    
    # Test valid message
    valid_message = "This is a longer message that should pass validation as it has more than ten words"
    assert validate_message(valid_message) == True

@pytest.mark.asyncio
async def test_telegram_listener():
    """Test Telegram listener"""
    with patch('telegram.ext.Updater') as mock_updater:
        listener = TelegramListener()
        
        # Test message handling
        update = Mock()
        update.message.text = "Test job posting"
        update.effective_chat.id = "123"
        
        context = Mock()
        
        result = await listener._handle_message(update, context)
        assert result['status'] in ['success', 'error']

def test_whatsapp_webhook():
    """Test WhatsApp webhook"""
    client = TestClient(router)
    
    # Test invalid signature
    response = client.post("/webhook/whatsapp", data={
        "Body": "Test message",
        "From": "+1234567890"
    })
    assert response.status_code == 403
    
    # Mock Twilio signature validation
    with patch('twilio.request_validator.RequestValidator.validate') as mock_validate:
        mock_validate.return_value = True
        
        response = client.post("/webhook/whatsapp", data={
            "Body": "Test message",
            "From": "+1234567890"
        })
        assert response.status_code == 200
        assert 'status' in response.json()