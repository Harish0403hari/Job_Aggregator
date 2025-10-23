import pytest
from distribution.whatsapp_sender import WhatsAppSender
from distribution.telegram_sender import TelegramSender
from distribution.scheduler import send_job_notifications, cleanup_expired_jobs
from unittest.mock import Mock, patch
from datetime import datetime

@pytest.fixture
def sample_job_data():
    return {
        'id': '123',
        'title': 'Software Engineer',
        'company': 'TechCorp',
        'location': 'New York City',
        'description': 'Sample job description',
        'salary': '$100k',
        'requirements': ['Python', 'Java'],
        'benefits': ['Health insurance'],
        'contact': {'email': 'test@example.com'},
        'created_at': datetime.utcnow().isoformat(),
        'status': 'active'
    }

@pytest.mark.asyncio
async def test_whatsapp_sender():
    """Test WhatsApp message sending"""
    with patch('twilio.rest.Client') as mock_client:
        sender = WhatsAppSender()
        result = await sender.send_job_posting(
            '+1234567890',
            sample_job_data()
        )
        assert result == True
        mock_client.messages.create.assert_called_once()

@pytest.mark.asyncio
async def test_telegram_sender():
    """Test Telegram message sending"""
    with patch('telegram.Bot') as mock_bot:
        sender = TelegramSender()
        result = await sender.send_job_posting(
            '123456789',
            sample_job_data()
        )
        assert result == True
        mock_bot.return_value.send_message.assert_called_once()

def test_send_job_notifications():
    """Test job notification distribution"""
    with patch('storage.db.DatabaseManager') as mock_db:
        mock_db.return_value.get_job.return_value = sample_job_data()
        
        distribution_list = [
            {'channel': 'whatsapp', 'contact': '+1234567890'},
            {'channel': 'telegram', 'contact': '123456789'}
        ]
        
        # Test successful sending
        result = send_job_notifications.apply(args=['123', distribution_list])
        assert result.successful()

def test_cleanup_expired_jobs():
    """Test expired jobs cleanup"""
    with patch('storage.db.DatabaseManager') as mock_db:
        # Mock expired jobs
        mock_db.return_value.list_jobs.return_value = [sample_job_data()]
        
        # Test cleanup execution
        cleanup_expired_jobs.apply()
        
        # Verify status update was called
        mock_db.return_value.update_job.assert_called_with(
            '123',
            {'status': 'expired'}
        )