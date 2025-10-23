from typing import Dict, Any
from .job_parser import JobParser
from ingestion.utils import validate_message
import re

job_parser = JobParser()

async def route_content(content: str) -> Dict[str, Any]:
    """Route content to appropriate parser based on content type"""
    if not validate_message(content):
        raise ValueError("Message does not meet minimum requirements")

    # Determine content type
    content_type = _determine_content_type(content)
    
    # Parse content based on type
    if content_type == "job_posting":
        return await job_parser.parse(content)
    else:
        raise ValueError(f"Unsupported content type: {content_type}")

def _determine_content_type(content: str) -> str:
    """Determine the type of content based on text patterns"""
    # Check for job posting indicators
    job_indicators = [
        r'(?i)job\s+posting',
        r'(?i)position\s+available',
        r'(?i)we\'re\s+hiring',
        r'(?i)job\s+opportunity',
        r'(?i)looking\s+for',
        r'(?i)required\s+skills',
        r'(?i)qualifications',
        r'(?i)experience\s+required',
        r'(?i)job\s+description'
    ]
    
    for pattern in job_indicators:
        if re.search(pattern, content):
            return "job_posting"
    
    # Default to unknown if no patterns match
    return "unknown"