import requests
import logging
import datetime

from utils.settings import API_URL, ACCESS_TOKEN
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

def add_user(id, username, real_name, lang):
    # Создаем таблицу Users
    
    data = {
        "tg_id": id,
        "username": username,
        "lang": lang
    }
    response = requests.post(f"{API_URL}/users/tg", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json=data)
    response.raise_for_status()

    
        
def check_user_exist(id):
    response = requests.get(f"{API_URL}/users/tg/{id}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'})
    return response


def get_user_sub(id):
    try:
        cursor.execute(f'''
        SELECT sub, sub_time, tokens_left FROM Users WHERE id = {id}
        ''')
        sub, sub_time, tokens = cursor.fetchone()
        return sub, sub_time, tokens
    except Exception as ex:
        logger.error(ex)
        connection.rollback()


def minus_tokens(id, tokens):
    try:
        cursor.execute(f'''
        UPDATE Users SET tokens_left = tokens_left - {tokens} WHERE id = {id}
        ''')
        connection.commit()
    except Exception as ex:
        logger.error(ex)
        connection.rollback()

def update_user_to_vip(id, sub):
    try:
        cursor.execute(f'''
        UPDATE Users SET sub = '{sub}', sub_time = '{datetime.datetime.now() + datetime.timedelta(days=30)}' WHERE id = {id}
        ''')
        connection.commit()
    except Exception as ex:
        logger.error(ex)
        connection.rollback()


def set_user_sub(id, sub, date):
    try:
        cursor.execute(f'''
        SELECT * FROM Users WHERE id = {id}
        ''')
        is_exist = cursor.fetchone()
        if is_exist is None:
            return False
        else:
            return True 
    except Exception as ex:
        logger.error(ex)
        connection.rollback()
        
        
