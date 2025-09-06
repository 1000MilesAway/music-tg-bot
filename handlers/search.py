import logging
import requests

from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton
from aiogram.methods import send_message
from aiogram.utils.deep_linking import create_deep_link, decode_payload
from aiogram.filters import Command
from aiogram.filters import CommandStart, CommandObject

from utils.phrases import get_translation
from utils.settings import API_URL, ACCESS_TOKEN

logger = logging.getLogger(__name__)
chat_router = Router()

domains = {
        "spotify": "https://open.spotify.com",
        "yandex":  "https://music.yandex.ru",
        "deezer": "https://www.deezer.com",
        "youtube": "https://music.youtube.com",
        "apple": "https://music.apple.com",
        "amazon": "https://music.amazon.com",
        "tiktok": "https://tiktok.com",
        "soundcloud": "https://soundcloud.com",
        "tidal": "https://tidal.com/",
        "bandcamp": "https://bandcamp.com/",
        "shazam": "https://www.shazam.com",
        "mts": "https://music.mts.ru"


}


def get_kb(user_lang, urls):
    buttons = []
    for name, url in urls.items():
        text = get_translation(f"{name}_button", user_lang)
        if url is None:
            text += get_translation("not_found", user_lang)
            url = domains.get(name, None)
            if not url: continue
        buttons.append([InlineKeyboardButton(url=url, text=text)]) #callback_data=f"{name}_button")
    kb = InlineKeyboardMarkup(
    inline_keyboard=buttons)
    
    return kb


def get_exceed_kb(user_lang) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🛒 Купить", callback_data="buy")],
        [InlineKeyboardButton(text="🔗 Поделиться", callback_data="share")],
        [InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@chat_router.message(F.text and F.text.startswith("https") and F.text.regexp(r'.*song.*|.*track.*|.*\?i=.*|.*watch\?v=.*|.*\?si=.*'))
async def search_tracks(message: Message):
    user_id = message.from_user.id
    user_lang = message.from_user.language_code
    message_text = message.text

    try:
        urls, text, image = api_search(message_text, user_id, "track")
        await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
    except requests.exceptions.HTTPError as http_err:
        if http_err.response.status_code == 402:
            await message.reply(text=get_translation("quota_exceed_prompt", user_lang), reply_markup=get_exceed_kb(user_lang))
            return
        error_msg = f"Ошибка API: {http_err.response.status_code}"
        await message.answer(text=error_msg)
        if http_err.response.text:
            try:
                error_data = http_err.response.json()
                error_msg = error_data.get("detail", error_msg)
            except ValueError:
                error_msg = http_err.response.text[:400]  # ограничиваем длину
        await send_message.SendMessage(chat_id=***REMOVED***, text=error_msg)
    except ModuleNotFoundError:
        await message.reply(text=get_translation("not_found_url", user_lang))


@chat_router.message(F.text and F.text.startswith("https") and F.text.regexp(r'.*album.*|.*playlist.*'))#F.regexp(r'.*album.*'))
async def search_albums(message: Message):
    user_id = message.from_user.id
    user_lang = message.from_user.language_code
    message_text = message.text

    try:
        urls, text, image = api_search(message_text, user_id, "album")
        await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
    except requests.exceptions.HTTPError as http_err:
        if http_err.response.status_code == 402:
            await message.reply(text=get_translation("quota_exceed_prompt", user_lang), reply_markup=get_exceed_kb(user_lang))
            return
        error_msg = f"Ошибка API: {http_err.response.status_code}"
        if http_err.response.text:
            try:
                error_data = http_err.response.json()
                error_msg = error_data.get("detail", error_msg)
            except ValueError:
                error_msg = http_err.response.text[:400]  # ограничиваем длину
        await message.reply(text=error_msg)

@chat_router.message(F.text)#F.regexp(r'.*album.*'))
async def search_custom(message: Message):
    user_id = message.from_user.id
    user_lang = message.from_user.language_code
    message_text = message.text

    if message_text.startswith("https"):
        await message.reply(text=get_translation("invalid_link",user_lang))
        return

    try:
        urls, text,  image = api_search_custom(message_text, user_id)
        if urls != {}:
            await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
        else:
            await message.reply(text="Not found")
    except requests.exceptions.HTTPError as http_err:
        if http_err.response.status_code == 402:
            await message.reply(text=get_translation("quota_exceed_prompt", user_lang), reply_markup=get_exceed_kb(user_lang))
            return
        error_msg = f"Ошибка API: {http_err.response.status_code}"
        if http_err.response.text:
            try:
                error_data = http_err.response.json()
                error_msg = error_data.get("detail", error_msg)
            except ValueError:
                error_msg = http_err.response.text[:400]  # ограничиваем длину
        await message.reply(text=error_msg)


# @chat_router.callback_query(F.data.regexp(r"^search_(.+)_button$"))
# # @chat_router.callback_query(F.data == 'search_yandex_button')
# async def track_click(callback: CallbackQuery):
#     try:
#         srv = callback.data.split("_")[1]
#         logger.info(f"{srv}: Click!")
        
#     except Exception as ex:
#         logger.error(ex)

def api_search(link, id, media_type="track"):
    """Отправляет ссылку в ваш API"""
    response = requests.post(f"{API_URL}/search/{media_type}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'url': link, 'tg_id': id})
    response.raise_for_status()
    result = response.json()
    if not result:
        raise ModuleNotFoundError
    try:
        if media_type == "track":
            text = f"{result['media_data']['title']}\n{result['media_data']['artists'][0]}"
        elif media_type == "album":
            text = f"{result['media_data']['album']}\n{result['media_data']['artists'][0]}"
    except Exception as e:
        logger.error(str(e))
        text = "No name"

    image = result["media_data"]["image"]
    for _, data in result["services_data"].items():
        if data is not None:
            if data["image"]:
                image = data["image"]
                break

    urls = {}
    for srv, data in result["services_data"].items():
        if data:
            urls[srv] = data["url"]
        else:
            urls[srv] = None

    if result["media_data"].get("srv") is not None:
        urls[result['media_data']['srv']] = link
    return urls, text, image
    

def api_search_custom(link, id):
    """Отправляет ссылку в ваш API"""
    response = requests.post(f"{API_URL}/search/custom", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'url': link, 'tg_id': id})
    response.raise_for_status()
    result = response.json()

    text = f"{result['media_data']['album']}\n{result['media_data']['artists'][0]}"
    image = result["media_data"]["image"]
    for _, data in result["services_data"].items():
        if data is not None:
            if data["image"]:
                image = data["image"]
                break

    urls = {}
    for srv, data in result["services_data"].items():
        if data:
            urls[srv] = data["url"]
        else:
            urls[srv] = None
    # urls[result['media_data']['srv']] = link
    return urls, text, image

    
