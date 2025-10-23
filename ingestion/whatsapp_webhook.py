from fastapi import APIRouter, Request, HTTPException
from twilio.request_validator import RequestValidator
from config import TWILIO_AUTH_TOKEN, WHATSAPP_NUMBER
from .utils import clean_message
from parser.content_router import route_content

router = APIRouter()

@router.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    """Handle incoming WhatsApp messages via Twilio webhook"""
    # Validate request is from Twilio
    validator = RequestValidator(TWILIO_AUTH_TOKEN)
    form_data = await request.form()
    
    # Get the URL and POST data
    url = str(request.url)
    signature = request.headers.get("X-Twilio-Signature", "")
    
    # Validate the request
    if not validator.validate(url, form_data, signature):
        raise HTTPException(status_code=403, detail="Invalid request signature")

    # Process the message
    message = clean_message(form_data.get("Body", ""))
    from_number = form_data.get("From", "")
    
    if from_number == WHATSAPP_NUMBER:
        try:
            # Route message to appropriate parser
            job_data = await route_content(message)
            return {"status": "success", "job_data": job_data}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    return {"status": "ignored", "message": "Message not from target number"}