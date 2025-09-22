from aiogram import types
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery

from utils.phrases import get_translation
from db.users import get_user
from utils.settings import BOT_USERNAME

referal_router = Router()





@referal_router.callback_query(F.data == "ref")  
async def menu_callback(callback: CallbackQuery):
    user_id = callback.message.chat.id
    user_data = get_user(user_id).json()
    user_lang = user_data["lang"]

    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"

    text = get_translation("ref_prompt", user_lang).format(referral_link)
    await callback.message.edit_text(text)
