from telegram.ext import Updater, MessageHandler, Filters, CallbackContext
from telegram import Update
from config import TELEGRAM_BOT_TOKEN
from .utils import clean_message
from parser.content_router import route_content

class TelegramListener:
    def __init__(self):
        self.updater = Updater(token=TELEGRAM_BOT_TOKEN, use_context=True)
        self.dispatcher = self.updater.dispatcher
        self._setup_handlers()

    def _setup_handlers(self):
        """Set up message handlers"""
        message_handler = MessageHandler(
            Filters.text & (~Filters.command),
            self._handle_message
        )
        self.dispatcher.add_handler(message_handler)

    async def _handle_message(self, update: Update, context: CallbackContext):
        """Handle incoming messages"""
        message = clean_message(update.message.text)
        chat_id = update.effective_chat.id
        
        # Route message to appropriate parser
        try:
            job_data = await route_content(message)
            # Process job data (implementation depends on your needs)
            return {"status": "success", "job_data": job_data}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def start(self):
        """Start the bot"""
        self.updater.start_polling()

    def stop(self):
        """Stop the bot"""
        self.updater.stop()