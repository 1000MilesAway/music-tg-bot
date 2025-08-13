import requests
import logging
import datetime

from utils.settings import API_URL, ACCESS_TOKEN
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

def create_payment(plan_id, user_id):
    data = {
        "plan_id": plan_id,
        "user_id": user_id,
    }
    response = requests.post(f"{API_URL}/payment", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=data)
    return response.json()


def cancel_payment(payment_id):
    response = requests.delete(f"{API_URL}/payment/{payment_id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    return response.json()