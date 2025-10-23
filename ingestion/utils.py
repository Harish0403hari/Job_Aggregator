import re
from typing import Dict, Any

def clean_message(message: str) -> str:
    """Clean and normalize message text"""
    # Remove extra whitespace
    message = " ".join(message.split())
    # Remove special characters
    message = re.sub(r'[^\w\s@.,!?-]', '', message)
    return message.strip()

def extract_metadata(message: str) -> Dict[str, Any]:
    """Extract metadata from message"""
    metadata = {
        "has_contact": bool(re.search(r'[\w\.-]+@[\w\.-]+', message)),  # Check for email
        "has_phone": bool(re.search(r'\d{10}|\d{3}[-.]?\d{3}[-.]?\d{4}', message)),  # Check for phone number
        "word_count": len(message.split()),
        "character_count": len(message)
    }
    return metadata

def validate_message(message: str) -> bool:
    """Validate if message meets minimum requirements"""
    if not message:
        return False
    
    # Check minimum length
    if len(message.split()) < 10:  # Require at least 10 words
        return False
    
    return True