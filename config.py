import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
WHATSAPP_NUMBER = os.getenv('WHATSAPP_NUMBER')

# Database Configuration
DB_TYPE = os.getenv('DB_TYPE', 'mongodb')
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/job_aggregator')
POSTGRES_URI = os.getenv('POSTGRES_URI', 'postgresql://user:password@localhost:5432/job_aggregator')

# Redis Configuration
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# API Configuration
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', '8000'))
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# Dashboard Configuration
DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', '8501'))

# NLP Configuration
SPACY_MODEL = 'en_core_web_sm'

# Webhook secret for WhatsApp (set this in your .env to secure the webhook)
WHATSAPP_WEBHOOK_SECRET = os.getenv('WHATSAPP_WEBHOOK_SECRET')

# Job Post Configuration
JOB_POST_EXPIRY_DAYS = 30
REQUIRED_JOB_FIELDS = ['title', 'company', 'location', 'description']
OPTIONAL_JOB_FIELDS = ['salary', 'requirements', 'benefits', 'contact']

# Distribution Configuration
MAX_RETRIES = 3
RETRY_DELAY = 60  # seconds
BATCH_SIZE = 100