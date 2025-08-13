import requests
import logging
import datetime

from utils.settings import API_URL, ACCESS_TOKEN
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

def get_daily_log():
    # Создаем таблицу Users
    response = requests.get(f"{API_URL}/info/daily", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    response.raise_for_status()
    return response

    