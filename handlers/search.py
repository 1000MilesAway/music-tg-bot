import logging
import asyncio
import datetime
import requests

from aiogram import F, Router
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton

from utils.phrases import get_translation
from utils.settings import API_URL, ACCESS_TOKEN

logger = logging.getLogger(__name__)
chat_router = Router()



# def is_valid(message):
#     if message.from_user.id in ADMIN_ID:
#         return True
#     sub, sub_time, tokens = get_user_sub(message.from_user.id)
#     if sub == "free":
#         if tokens > 0: #ВЕРНУТЬ ОБРАТНО
#             return True
#         else:
#             return False
#     if sub == "vip":
#         cur_date = datetime.datetime.now()
#         if sub_time > cur_date:
#             return True
#         else:
#             return False

def get_kb(user_lang, urls):
    buttons = []
    for name, url in urls.items():
        text = get_translation(f"{name}_button", user_lang)
        if url is None:
            text += get_translation("not_found", user_lang)
            buttons.append([InlineKeyboardButton(url=url, text=text, callback_data=f"{name}_button")])
            continue
        buttons.append([InlineKeyboardButton(url=url, text=text, callback_data=f"{name}_button")]) #callback_data=f"{name}_button")
    kb = InlineKeyboardMarkup(
    inline_keyboard=buttons)
    
    return kb

# HTTPS_LINK_REGEX = r'https?://\S+'


# @chat_router.message(F.regexp(HTTPS_LINK_REGEX))
@chat_router.message(F.text and F.text.startswith("https"))
async def echo(message: Message):
    user_id = message.from_user.id
    user_lang = message.from_user.language_code
    message_text = message.text

    try:
        urls, text, image = send_to_api(message_text, user_id)
        await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
    except requests.exceptions.HTTPError as http_err:
        error_msg = f"Ошибка API: {http_err.response.status_code}"
        if http_err.response.text:
            try:
                error_data = http_err.response.json()
                error_msg = error_data.get("detail", error_msg)
            except ValueError:
                error_msg = http_err.response.text[:400]  # ограничиваем длину
        await message.reply(text=error_msg)



def send_to_api(link, id):
    """Отправляет ссылку в ваш API"""
    if 1:
        response = requests.post(f"{API_URL}/search/tracks", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'url': link, 'tg_id': id})
        response.raise_for_status()
        result = response.json()
    
        text = f"{result['track_data']['title']}\n{result['track_data']['artists'][0]}"
        image = result["track_data"]["image"]
        if image is None:
            for _, data in result["services_data"].items():
                if data["image"]:
                    image = data["image"]
                    break

        urls = {}
        for srv, data in result["services_data"].items():
            if data:
                urls[srv] = data["url"]
            else:
                urls[srv] = None
        return urls, text, image

    
TEXT = {
    "yandex": "Ссылка на яндекс музыку",
    "spotify": "Ссылка на Spotify",
    "deezer": "Ссылка на Deezer",
    "youtube": "Ссылка на YouTube Music",
}