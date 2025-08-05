import logging

from db.users import add_user, check_user_exist



logger = logging.getLogger(__name__)

def register_handlers(message):
    try:
        resp = check_user_exist(message.from_user.id)
        if resp.status_code == 404:
            add_user(message.from_user.id, message.from_user.username, message.from_user.first_name, message.from_user.language_code)
    except Exception as ex:
        logger.error(ex)