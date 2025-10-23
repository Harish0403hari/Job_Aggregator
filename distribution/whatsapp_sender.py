from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, WHATSAPP_NUMBER
from typing import Dict, Any

class WhatsAppSender:
    def __init__(self):
        self.client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        self.from_number = f"whatsapp:{WHATSAPP_NUMBER}"

    async def send_job_posting(self, to_number: str, job_data: Dict[str, Any]) -> bool:
        """Send job posting via WhatsApp"""
        try:
            message = self._format_job_message(job_data)
            
            # Format the to number
            to_number = f"whatsapp:{to_number}"
            
            # Send the message
            self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            return True
        except Exception as e:
            print(f"Error sending WhatsApp message: {str(e)}")
            return False

    def _format_job_message(self, job_data: Dict[str, Any]) -> str:
        """Format job data into a WhatsApp message"""
        message = [
            f"🔍 *New Job Opening*",
            f"",
            f"*{job_data['title']}*",
            f"*Company:* {job_data['company']}",
            f"*Location:* {job_data['location']}"
        ]
        
        if job_data.get('salary'):
            message.append(f"*Salary:* {job_data['salary']}")
        
        message.extend([
            f"",
            f"*Description:*",
            job_data['description'][:200] + "..."  # Truncate long descriptions
        ])
        
        if job_data.get('requirements'):
            message.extend([
                f"",
                f"*Key Requirements:*"
            ] + [f"• {req}" for req in job_data['requirements'][:3]])  # Show top 3 requirements
        
        if job_data.get('contact'):
            message.extend([
                f"",
                f"*Contact:*"
            ] + [f"• {k}: {v}" for k, v in job_data['contact'].items()])
        
        return "\n".join(message)