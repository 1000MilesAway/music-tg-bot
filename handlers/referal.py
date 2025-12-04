from aiogram import types
from aiogram import Router, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from utils.phrases import get_translation
from utils.settings import BOT_USERNAME
from utils.state_manager import get_user_state_data

referal_router = Router()

def get_main_menu_kb(user_lang, url) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=get_translation("invite_button", user_lang), url=url)],
        
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_back_kb(user_lang):  
    buttons = []

    buttons.append([InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb



@referal_router.callback_query(F.data == "ref")  
async def menu_callback(callback: CallbackQuery, state: FSMContext):
    user_id, user_lang = await get_user_state_data(state)

    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{user_id}"

    text = get_translation("menu_prompt", user_lang)
    await callback.answer()

    path_to_photo = "./media/ref_img.jpg"
    await callback.message.answer(get_translation("ref_prompt_pre", user_lang))
    await callback.message.answer_photo(photo=types.FSInputFile(path=path_to_photo), caption=text, reply_markup=get_main_menu_kb(user_lang, referral_link))
