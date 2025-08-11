import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import LabeledPrice, Message, Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup

# from utils.register import register_handlers
from utils.phrases import get_translation
from db.users import get_user, get_user_sub, get_plans, update_settings

from urllib.parse import urlparse

logger = logging.getLogger(__name__)
settings_router = Router()

class Settings(StatesGroup):
    pass

def get_settings_kb(filter_srvc):  
    builder = InlineKeyboardBuilder()  
    for k, v in filter_srvc.items():
        text = f"✅ {k}" if v else  f"❌ {k}"
        builder.button(text=text, callback_data=f"switch_{k}_button")  

    

    builder.button(text="Menu", callback_data="menu")
    builder.adjust(*[2] * (len(filter_srvc) // 2 + 1), 1)
    return builder.as_markup()

@settings_router.callback_query(F.data == "settings")  
async def settings_menu(update: Message | CallbackQuery, state: FSMContext):
    try:
        if isinstance(update, CallbackQuery):
            message = update.message
        else:
            message = update
        user_data = get_user(message.chat.id).json()
        user_lang = message.from_user.language_code
        user_filters = eval(user_data["enabled_services"])
        await state.update_data(user_filters=user_filters)

        await message.edit_text(text="Change services enabled", reply_markup=get_settings_kb(user_filters))

        
    except Exception as ex:
        logger.error(ex)

@settings_router.callback_query(F.data.regexp(r"^switch_(.+)_button$"))
async def settings_swtich(callback: CallbackQuery, state: FSMContext):
    try:
        user_lang = callback.from_user.language_code
        srvc = callback.data.split("_")[1]

        user_data = await state.get_data()
        user_filters = user_data.get("user_filters")

        user_filters[srvc] = 0 if user_filters[srvc] else 1

        await state.update_data(user_filters=user_filters)
        update_settings(callback.from_user.id, user_filters)

        await callback.message.edit_text(
            text="Change services enabled",  
            reply_markup=get_settings_kb(user_filters) 
        )
        
        await callback.answer()
    except Exception as ex:
        logger.error(ex)