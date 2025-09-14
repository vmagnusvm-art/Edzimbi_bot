import os
from dotenv import load_dotenv

load_dotenv()

# Configuration Telegram
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Configuration API Économique
ECONOMIC_API_KEY = os.getenv('ECONOMIC_API_KEY', 'demo')
ECONOMIC_API_URL = os.getenv('ECONOMIC_API_URL', 'https://eodhd.com/api/economic-events')

# Timezone
TIMEZONE = 'Africa/Douala'

# Paramètres de l'application
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'