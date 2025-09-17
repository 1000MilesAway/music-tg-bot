import os
from dotenv import load_dotenv

load_dotenv()
TG_TOKEN = os.getenv('TG_TOKEN', '***REMOVED***')
ADMIN_ID = [***REMOVED***, ***REMOVED***]

IS_PROD = os.getenv("IS_PROD", False)
if IS_PROD:
    API_URL = 'http://api:8000'
    BOT_USERNAME = "linkulus_bot"
    YOOKASSA_ID = os.getenv("YOOKASSA_ID",1158210)
    YOOKASSA_TOKEN = os.getenv('YOOKASSA_TOKEN', "***REMOVED***")
else:
    API_URL = 'http://localhost:8000'
    BOT_USERNAME = "pixera_alert_bot"
    YOOKASSA_ID = os.getenv("YOOKASSA_ID",1123694)
    YOOKASSA_TOKEN = os.getenv('YOOKASSA_TOKEN', "***REMOVED***")

ACCESS_TOKEN = 'token'
