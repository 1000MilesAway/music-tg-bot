import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton
from aiogram.types import CallbackQuery
from aiogram.fsm.state import StatesGroup

from utils.phrases import get_translation
from utils.state_manager import get_user_state_data, get_user_services
from db.users import get_user, get_system_enabled_services, add_srvc, delete_srvc

logger = logging.getLogger(__name__)
settings_router = Router()

def get_settings_kb(filter_srvc, system_services, user_lang):  
    buttons = []
    for i, sys_srvc in enumerate(system_services):
        if sys_srvc["id"] in [x["id"] for x in  filter_srvc]:
            text = f"✅ {get_translation(sys_srvc['name']+'_button', user_lang)}"
            buttons.append([InlineKeyboardButton(text=text, callback_data=f"switch_{sys_srvc['id']}_button")])
        else:
            text = f"❌ {get_translation(sys_srvc['name']+'_button', user_lang)}"
            buttons.append([InlineKeyboardButton(text=text, callback_data=f"switch_{sys_srvc['id']}_button")])

    buttons.append([InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb

@settings_router.callback_query(F.data == "settings")  
async def settings_menu(callback: CallbackQuery, state: FSMContext):
    try:
        message = callback.message
        
        user_id, user_lang = await get_user_state_data(state)
        user_filters = await get_user_services(state)
        
        system_services = get_system_enabled_services()
        await state.update_data(user_filters=user_filters)
        await state.update_data(system_services=system_services)
        
        await message.edit_text(text=get_translation("settings_prompt", user_lang), reply_markup=get_settings_kb(user_filters, system_services, user_lang))

        
    except Exception as ex:
        logger.error(ex)

@settings_router.callback_query(F.data.regexp(r"^switch_(.+)_button$"))
async def settings_swtich(callback: CallbackQuery, state: FSMContext):
    try:
        srvc = int(callback.data.split("_")[1])
        
        user_id, user_lang = await get_user_state_data(state)
        user_filters = await get_user_services(state)
        
        system_services = get_system_enabled_services()

        service = next(filter(lambda x: x['id'] == srvc, system_services), None)
        if service in user_filters:
            delete_srvc(callback.from_user.id, service)
            user_filters = list(filter(lambda x: x['id'] != srvc, user_filters))
        else:
            add_srvc(callback.from_user.id, service)
            user_filters.append(service)


        await state.update_data(user_filters=user_filters)


        await callback.message.edit_text(text=get_translation("settings_prompt", user_lang), reply_markup=get_settings_kb(user_filters, system_services, user_lang))

        await callback.answer()
    except Exception as ex:
        logger.error(ex)