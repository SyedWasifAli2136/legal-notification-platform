# ========================================
# config.py
# ========================================
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Webhook Configuration
    WEBHOOK_URL = os.getenv('WEBHOOK_URL')
    
    # File Configuration
    EXCEL_FILE = 'contacts.xlsx'
    
    # OPTIMAL TIMING SETTINGS FOR REAL-TIME CONVERSATIONS
    CALL_DELAY = 15              # Reduced from 15 seconds between calls
    SPEECH_TIMEOUT = 2           # Seconds to wait after speech stops (was 2)
    TOTAL_TIMEOUT = 2            # Maximum seconds to listen (was 8)
    PARTIAL_TIMEOUT = 1          # Timeout for partial speech detection 3 sec
    
    # Voice Settings (Optional optimizations)
    VOICE = 'Google.en-US-Journey-F'              # Fast and natural voice
    # LANGUAGE = 'en-US'           # US English for fastest processing