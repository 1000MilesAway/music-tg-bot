from aiogram import types
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery

from utils.phrases import get_translation
from db.users import get_user

from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

# from utils.register import register_handlers
from utils.phrases import get_translation
from handlers.feedback import FeedbackState, get_cancel_kb
from utils.search_api import create_share_link

menu_router = Router()

def get_main_menu_kb(user_lang) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=get_translation("search_settings_button", user_lang), callback_data="settings")],
        [InlineKeyboardButton(text=get_translation("ref_button", user_lang), callback_data="ref")],
        # [InlineKeyboardButton(text=get_translation("ref_button", user_lang), switch_inline_query="share")],
        [InlineKeyboardButton(text=get_translation("buy_button", user_lang), callback_data="buy")],
        [InlineKeyboardButton(text=get_translation("language_button", user_lang), callback_data="language")],
        
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@menu_router.message(Command(commands=["start", "help"]))
async def cmd_start(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    user_data = get_user(user_id).json()
    user_lang = user_data["lang"]
    # user_lang = message.from_user.language_code
    
    text = message.text
    args = text.split(" ")[-1] if text.startswith("/start") else None
    if args.startswith("feedback"):
        # Извлекаем ID товара из аргумента
        await message.reply(get_translation("feedback_prompt", user_lang), parse_mode="HTML", reply_markup=get_cancel_kb(user_lang))
        await state.set_state(FeedbackState.waiting_for_feedback)
        return
    
    if args.startswith("share"):
        state_data = await state.get_data()
        urls = state_data.get("urls")
        img = state_data.get("img")
        share_url = await create_share_link(user_id, urls, img)
        text = get_translation("share_prompt", user_lang).format(share_url)
        await message.answer(text)
        return
        
    await message.answer(get_translation("menu_prompt", user_lang), reply_markup=get_main_menu_kb(user_lang))

@menu_router.callback_query(F.data == "menu")  
async def menu_callback(callback: CallbackQuery):
    user_id = callback.message.chat.id
    user_data = get_user(user_id).json()
    user_lang = user_data["lang"]
    await callback.message.edit_text(get_translation("menu_prompt", user_lang), reply_markup=get_main_menu_kb(user_lang))
