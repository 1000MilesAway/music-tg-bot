import logging
import requests
import tempfile
from pathlib import Path

from aiogram import F, Router
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.methods import send_message
from aiogram.exceptions import TelegramBadRequest


from utils.phrases import get_translation
from utils.settings import ADMIN_ID, BOT_USERNAME
from utils.search_api import api_search, api_search_custom, recognize_audio
from utils.state_manager import get_user_state_data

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

page = """
Google <a href='google.com'>ссылка</a>
Yandex <a href='yandex.ru'>ссылка</a>

"""


def get_kb(user_lang, urls, multilink):
    buttons = []
    for name, url in urls.items():
        text = get_translation(f"{name}_button", user_lang)
        if url is None:
            text += get_translation("not_found", user_lang)
            url = domains.get(name, None)
            if not url: continue
        buttons.append([InlineKeyboardButton(url=url, text=text)]) #callback_data=f"{name}_button")
    
    url = f"https://t.me/{BOT_USERNAME}?start=feedback"
    buttons.append([InlineKeyboardButton(text=get_translation("feedback_button", user_lang), url=url)]) 
    
    buttons.append([InlineKeyboardButton(text=get_translation("share_button", user_lang), url=multilink)])
    
    
    kb = InlineKeyboardMarkup(
    inline_keyboard=buttons)
    
    return kb

def get_exceed_kb(user_lang) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=get_translation("buy_button", user_lang), callback_data="buy")],
        [InlineKeyboardButton(text=get_translation("ref_button", user_lang), callback_data="share")],
        [InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@chat_router.message(F.text and F.text.startswith("https") and F.text.regexp(r'.*song.*|.*track.*|.*\?i=.*|.*watch\?v=.*|.*\?si=.*|.*soundcloud.*|.*.link.*'))
async def search_tracks(message: Message, state: FSMContext):
    user_id, user_lang = await get_user_state_data(state)
    message_text = message.text

    try:
        urls, text, image, multilink = api_search(message_text, user_id, "track")
        await state.update_data(urls=urls, img=image)
        if text:
            await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls, multilink))
            # await message.answer(text="aaa", reply_markup=get_callback_kb(user_lang))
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
        for admin in ADMIN_ID:
            await send_message.SendMessage(chat_id=admin, text=error_msg)
    except ModuleNotFoundError:
        await message.reply(text=get_translation("not_found_url", user_lang))
    except TelegramBadRequest as e:
        await message.reply_photo(photo=image, reply_markup=get_kb(user_lang, urls))


@chat_router.message(F.text and F.text.startswith("https") and F.text.regexp(r'.*album.*|.*playlist.*'))#F.regexp(r'.*album.*'))
async def search_albums(message: Message, state: FSMContext):
    user_id, user_lang = await get_user_state_data(state)
    message_text = message.text

    try:
        urls, text, image, multilink = api_search(message_text, user_id, "album")
        if text:
                await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls, multilink))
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
async def search_custom(message: Message, state: FSMContext):
    user_id, user_lang = await get_user_state_data(state)
    message_text = message.text

    if message_text.startswith("https"):
        await message.reply(text=get_translation("invalid_link",user_lang))
        return

    try:
        urls, text,  image, multilink = api_search_custom(message_text, user_id)
        if urls != {}:
            await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls, multilink))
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


    
@chat_router.message(F.voice)
async def search_voice(message: Message, state: FSMContext):
    try:
        user_id, user_lang = await get_user_state_data(state)
        file_id = message.voice.file_id
        file_info = await message.bot.get_file(file_id)
            
        # Создаем временный файл
        with tempfile.NamedTemporaryFile(delete=False, suffix='.ogg') as temp_file:
            temp_path = Path(temp_file.name)
            await message.bot.download_file(file_info.file_path, temp_path)
            result = await recognize_audio(temp_path)
                
        # Удаляем временный файл после обработки
        temp_path.unlink()
            
        if result.get("track", None):
            res_url = result["track"]["share"]["href"]
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'application/json'
            }
            resp = requests.get(res_url, headers=headers, allow_redirects=True)
            shazam_url = resp.url
            try:
                urls, text, image, multilink = api_search(shazam_url, user_id, "audio")
                await message.reply_photo(photo=image, caption=text, reply_markup=get_kb(user_lang, urls, multilink))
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

