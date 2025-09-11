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
from aiogram.exceptions import TelegramBadRequest

from utils.phrases import get_translation
from utils.settings import API_URL, ACCESS_TOKEN, BOT_USERNAME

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
    
    url = f"https://t.me/{BOT_USERNAME}?start=feedback"
    buttons.append([InlineKeyboardButton(text=get_translation("feedback_button", user_lang), url=url)]) #callback_data="feedback"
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
        if text:
            await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
        else:
            await message.reply_photo(photo=image, reply_markup=get_kb(user_lang, urls))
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
    except TelegramBadRequest:
        await message.reply_photo(photo=image, reply_markup=get_kb(user_lang, urls))


@chat_router.message(F.text and F.text.startswith("https") and F.text.regexp(r'.*album.*|.*playlist.*'))#F.regexp(r'.*album.*'))
async def search_albums(message: Message):
    user_id = message.from_user.id
    user_lang = message.from_user.language_code
    message_text = message.text

    try:
        urls, text, image = api_search(message_text, user_id, "album")
        if text:
                await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls))
        else:
            await message.reply_photo(photo=image, reply_markup=get_kb(user_lang, urls))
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
    except ModuleNotFoundError:
        await message.reply(text=get_translation("not_found_url", user_lang))
    except TelegramBadRequest:
        await message.reply_photo(photo=image, reply_markup=get_kb(user_lang, urls))
        
        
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
        text = None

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


from utils.settings import IS_PROD
if not IS_PROD:
    from shazamio import Shazam
    import tempfile
    from pathlib import Path
    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning) 
    
    async def recognize(filename):
        shazam = Shazam()
        out = await shazam.recognize_song(filename) # slow and deprecated, don't use this!
        #   out = await shazam.recognize('sold_world.ogg')  # rust version, use this!
        return out

    
    @chat_router.message(F.voice)
    async def search_voice(message: Message):
        try:
            user_id = message.from_user.id
            user_lang = message.from_user.language_code
            file_id = message.voice.file_id
            file_info = await message.bot.get_file(file_id)
            
            # Создаем временный файл
            with tempfile.NamedTemporaryFile(delete=False, suffix='.ogg') as temp_file:
                temp_path = Path(temp_file.name)
                await message.bot.download_file(file_info.file_path, temp_path)
                result = await recognize(temp_path)
                
            # Удаляем временный файл после обработки
            temp_path.unlink()
            
            if result.get("track", None):
                res_url = result["track"]["share"]["href"]
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    # 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                    'Accept': 'application/json'
                }
                resp = requests.get(res_url, headers=headers, allow_redirects=True)
                shazam_url = resp.url
                try:
                    urls, text, image = api_search(shazam_url, user_id, "album")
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
                
            else:
                await message.answer("Не распознано")
            
        except Exception as e:
            print(f"Ошибка: {e}")
            await message.answer("Ошибка обработки голосового сообщения")

