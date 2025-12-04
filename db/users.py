import requests
import logging
import datetime

from utils.settings import API_URL, ACCESS_TOKEN
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

def add_user(id, username, real_name, lang, referrer_id):
    # Создаем таблицу Users
    data = {
        "tg_id": id,
        "username": username,
        "lang": lang,
        "ref_id": referrer_id
    }
    response = requests.post(f"{API_URL}/tg/users", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=data)
    response.raise_for_status()
    return response

    
        
def get_user(id):
    response = requests.get(f"{API_URL}/tg/users/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    return response

def get_system_enabled_services():
    response = requests.get(f"{API_URL}/services/enabled", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    response.raise_for_status()
    data = response.json()
    return data

def get_user_sub(id):
    
    response = get_user(id)
    response.raise_for_status()
    data = response.json()
    return data["sub_id"], data["sub_expire"]

def get_plans():
    response = requests.get(f"{API_URL}/plans", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    response.raise_for_status()
    data = response.json()
    return data

def add_srvc(id, setting):
    data = {
        "enabled_services": str(setting)
    }
    response = requests.post(f"{API_URL}/tg/users/services/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=setting)
    return response


def delete_srvc(id, setting):
    response = requests.delete(f"{API_URL}/tg/users/services/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=setting)
    return response


def update_user_lang(id, lang):
    data = {
        "lang": lang,
    }
    response = requests.post(f"{API_URL}/tg/users/lang/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=data)
    response.raise_for_status()
    
    
def update_user(id, data):
    response = requests.put(f"{API_URL}/tg/users/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=data)
    response.raise_for_status()
    return response