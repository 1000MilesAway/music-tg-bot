from aiogram import types
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery

from utils.phrases import get_translation
from db.users import get_user
from utils.settings import BOT_USERNAME

referal_router = Router()

def get_main_menu_kb(user_lang) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=get_translation("search_settings_button", user_lang), callback_data="settings")],
        [InlineKeyboardButton(text="🔗 Поделиться", callback_data="share")],
        [InlineKeyboardButton(text="🛒 Купить", callback_data="buy")],
        
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)



@referal_router.callback_query(F.data == "share")  
async def menu_callback(callback: CallbackQuery):
    user_id = callback.message.chat.id
    user_data = get_user(user_id).json()
    user_lang = user_data["lang"]

    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"

    text = f"Ваша реферальная ссылка: {referral_link}"
    await callback.message.edit_text(text)
