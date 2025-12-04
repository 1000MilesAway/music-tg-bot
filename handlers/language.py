import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from aiogram.fsm.state import StatesGroup

from utils.phrases import get_translation
from db.users import get_user, update_user_lang
from utils.state_manager import get_user_state_data, update_user_state_data
logger = logging.getLogger(__name__)
language_router = Router()

class Settings(StatesGroup):
    pass


def get_language_kb(current_lang: str) -> InlineKeyboardMarkup:
    buttons = []

    langs = {"en": "🇺🇸 English", "fr": "🇫🇷 Français", "es": "🇪🇸 Español", "pt": "🇵🇹 Português", "de": "🇩🇪 Deutsch","it": "🇮🇹 Italiano", "ru": "🇷🇺 Русский" , "ua": "🇺🇦 Українська", "jp": "🇯🇵 日本語","zh": "🇨🇳 中文","ko": "🇰🇷 한국어",
             "hi": "🇮🇳 हिन्दी", "tr": "🇹🇷 Türkçe","ar": "🇦🇪 عربي"}

    for code, title in langs.items():
        if code == current_lang:
            text = f"{title}"
        else:
            text = f"{title}"
        buttons.append(
            [InlineKeyboardButton(text=text, callback_data=f"set_lang_{code}")]
        )

    buttons.append(
        [InlineKeyboardButton(text=get_translation("back_button", current_lang), callback_data="menu")]
    )

    return InlineKeyboardMarkup(inline_keyboard=buttons)


@language_router.callback_query(F.data == "language")
async def language_menu(callback: CallbackQuery, state: FSMContext):
    try:
        user_id, user_lang = await get_user_state_data(state)
        message = callback.message

        await state.update_data(user_lang=user_lang)

        await message.edit_text(
            text=get_translation("choose_language_prompt", user_lang),
            reply_markup=get_language_kb(user_lang)
        )

    except Exception as ex:
        logger.error(ex)

# @language_router.callback_query(F.data.regexp(r"^set_lang_(ru|en|fr)$"))
@language_router.callback_query(F.data.startswith("set_lang_"))
async def set_language(callback: CallbackQuery, state: FSMContext):
    try:
        new_lang = callback.data.split("_")[2]

        message = callback.message

        # обновляем язык в БД
        # update_user_lang(callback.from_user.id, new_lang)

        # await state.update_data(user_lang=new_lang)

        await update_user_state_data(state, lang=new_lang)


        await callback.answer(get_translation("language_changed", new_lang))
        
        await message.edit_text(
            text=get_translation("choose_language_prompt", new_lang),
            reply_markup=get_language_kb(new_lang)
        )

    except Exception as ex:
        logger.error(ex)
