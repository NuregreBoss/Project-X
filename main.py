import random
import logging
import sys
import os

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    from dotenv import load_dotenv
except ImportError as e:
    print("Error importing telegram library. Please install it with: pip install python-telegram-bot python-dotenv")
    print(f"Import error: {e}")
    sys.exit(1)

# Загружаем переменные окружения из .env файла
load_dotenv()

# Check version compatibility
try:
    import telegram
    version = telegram.__version__
    major_version = int(version.split('.')[0])
    if major_version < 20:
        print(f"Warning: python-telegram-bot version {version} detected. Version 20.0 or higher is required.")
        print("Please upgrade with: pip install --upgrade python-telegram-bot")
        sys.exit(1)
except (AttributeError, ValueError):
    pass

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Read bot token from environment variable
def get_bot_token():
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in .env file!")
        logger.error("Please create .env file with TELEGRAM_BOT_TOKEN=your_token")
        return None
    return token

# Command handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    await update.message.reply_text(
        'Hello! I am a random number generator bot.\n'
        'Send me any message or use /random to get a random number between 1 and 1000!'
    )

async def random_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generate and send a random number between 1 and 1000."""
    number = random.randint(1, 1000)
    await update.message.reply_text(f'🎲 Your random number is: **{number}**', parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle any text message by generating a random number."""
    number = random.randint(1, 1000)
    await update.message.reply_text(f'🎲 Your random number is: **{number}**', parse_mode='Markdown')

def main():
    """Start the bot."""
    # Get bot token
    token = get_bot_token()
    if not token:
        logger.error("Bot token not found. Please check .env file.")
        return
    
    # Create the Application
    application = Application.builder().token(token).build()
    
    # Register command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("random", random_number))
    
    # Register message handler for any text message
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    logger.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
