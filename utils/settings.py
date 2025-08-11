import os
from dotenv import load_dotenv

load_dotenv()
TG_TOKEN = os.getenv('TG_TOKEN', '***REMOVED***')
# CAI_TOKEN = os.getenv('CAI_TOKEN')
# XROCKET_TOKEN = os.getenv('XROCKET_TOKEN')
# ADMIN_ID = [int(i) for i in os.getenv('ADMIN_ID').strip().split(',')]
DELAY = os.getenv('DELAY', 5)

IS_PROD = os.getenv("IS_PROD", False)
if IS_PROD:
    API_URL = 'http://api:8000'
else:
    API_URL = 'http://localhost:8000'

ACCESS_TOKEN = 'token'
