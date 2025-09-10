import os
from dotenv import load_dotenv

load_dotenv()
TG_TOKEN = os.getenv('TG_TOKEN', '***REMOVED***')
ADMIN_ID = [***REMOVED***, ***REMOVED***]
DELAY = os.getenv('DELAY', 5)

IS_PROD = os.getenv("IS_PROD", False)
if IS_PROD:
    API_URL = 'http://api:8000'
    BOT_USERNAME = "linkulus_bot"
else:
    API_URL = 'http://localhost:8000'
    BOT_USERNAME = "pixera_alert_bot"

ACCESS_TOKEN = 'token'
