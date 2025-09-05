from aiogram import types
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery

from utils.phrases import get_translation
from db.users import get_user

menu_router = Router()

def get_main_menu_kb() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
        [InlineKeyboardButton(text="🔗 Поделиться", callback_data="share")],
        [InlineKeyboardButton(text="🛒 Купить", callback_data="buy")],
        
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@menu_router.message(Command(commands=["start", "help"]))
async def cmd_start(message: types.Message):
    user_lang = message.from_user.language_code
    await message.answer(get_translation("menu_prompt", user_lang), reply_markup=get_main_menu_kb())

@menu_router.callback_query(F.data == "menu")  
async def menu_callback(callback: CallbackQuery):
    user_id = callback.message.chat.id
    user_data = get_user(user_id).json()
    user_lang = user_data["lang"]
    await callback.message.edit_text(get_translation("menu_prompt", user_lang), reply_markup=get_main_menu_kb())
