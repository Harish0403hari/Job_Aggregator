from celery import Celery
from typing import List, Dict, Any
from datetime import datetime, timedelta
from storage.db import DatabaseManager
from .whatsapp_sender import WhatsAppSender
from .telegram_sender import TelegramSender
from config import REDIS_URL, MAX_RETRIES, RETRY_DELAY, BATCH_SIZE

# Initialize Celery
celery_app = Celery('job_scheduler', broker=REDIS_URL)

# Initialize senders
whatsapp_sender = WhatsAppSender()
telegram_sender = TelegramSender()

@celery_app.task(bind=True, max_retries=MAX_RETRIES)
def send_job_notifications(self, job_id: str, distribution_list: List[Dict[str, Any]]):
    """Send job notifications to subscribers"""
    try:
        # Get job data
        db = DatabaseManager()
        job_data = db.get_job(job_id)
        
        if not job_data:
            raise ValueError(f"Job with ID {job_id} not found")
        
        # Process each recipient in batches
        for i in range(0, len(distribution_list), BATCH_SIZE):
            batch = distribution_list[i:i + BATCH_SIZE]
            
            for recipient in batch:
                if recipient['channel'] == 'whatsapp':
                    success = await whatsapp_sender.send_job_posting(
                        recipient['contact'],
                        job_data
                    )
                elif recipient['channel'] == 'telegram':
                    success = await telegram_sender.send_job_posting(
                        recipient['contact'],
                        job_data
                    )
                else:
                    print(f"Unsupported channel: {recipient['channel']}")
                    continue
                
                if not success:
                    print(f"Failed to send notification to {recipient['contact']}")
        
    except Exception as e:
        print(f"Error in send_job_notifications: {str(e)}")
        # Retry after delay
        self.retry(exc=e, countdown=RETRY_DELAY)
    finally:
        db.close()

@celery_app.task
def cleanup_expired_jobs():
    """Clean up expired job postings"""
    try:
        db = DatabaseManager()
        # Get jobs older than 30 days
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        # Update status to 'expired'
        expired_jobs = db.list_jobs({
            'status': 'active',
            'created_at': {'$lt': cutoff_date}
        })
        
        for job in expired_jobs:
            db.update_job(job['id'], {'status': 'expired'})
            
    except Exception as e:
        print(f"Error in cleanup_expired_jobs: {str(e)}")
    finally:
        db.close()

# Schedule periodic tasks
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    # Run cleanup_expired_jobs every day at midnight
    sender.add_periodic_task(
        crontab(hour=0, minute=0),
        cleanup_expired_jobs.s(),
    )