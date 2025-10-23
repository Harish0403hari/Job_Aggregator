from telegram import Bot
from typing import Dict, Any
from config import TELEGRAM_BOT_TOKEN

class TelegramSender:
    def __init__(self):
        self.bot = Bot(token=TELEGRAM_BOT_TOKEN)

    async def send_job_posting(self, chat_id: str, job_data: Dict[str, Any]) -> bool:
        """Send job posting via Telegram"""
        try:
            message = self._format_job_message(job_data)
            
            # Send the message
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode='Markdown'
            )
            return True
        except Exception as e:
            print(f"Error sending Telegram message: {str(e)}")
            return False

    def _format_job_message(self, job_data: Dict[str, Any]) -> str:
        """Format job data into a Telegram message"""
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