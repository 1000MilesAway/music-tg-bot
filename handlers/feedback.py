import logging
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery

from utils.phrases import get_translation
from utils.settings import ADMIN_ID
from db.users import get_user
from utils.state_manager import get_user_state_data

logger = logging.getLogger(__name__)


feedback_router = Router()

def get_back_kb(user_lang):  
    buttons = []

    buttons.append([InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb

def get_cancel_kb(user_lang):  
    buttons = []

    buttons.append([InlineKeyboardButton(text=get_translation("cancel_button", user_lang), callback_data="cancel_feedback")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb

class FeedbackState(StatesGroup):
    waiting_for_feedback = State()

@feedback_router.message(Command(commands=["feedback"]))
async def leave_feedback_cmd(message: Message, state: FSMContext):
    try:
        user_id, user_lang = await get_user_state_data(state)

        await message.reply(get_translation("feedback_prompt", user_lang), parse_mode="HTML", reply_markup=get_cancel_kb(user_lang))
        await state.set_state(FeedbackState.waiting_for_feedback)
    except Exception as ex:
        logger.error(ex)

@feedback_router.callback_query(F.data == "feedback")
async def leave_feedback(callback: CallbackQuery, state: FSMContext):
    try:
        message = callback.message
        user_data = get_user(message.chat.id).json()
        user_lang = user_data["lang"]
        await message.reply(get_translation("feedback_prompt", user_lang), parse_mode="HTML", reply_markup=get_cancel_kb(user_lang))
        await state.set_state(FeedbackState.waiting_for_feedback)
    except Exception as ex:
        logger.error(ex)


@feedback_router.callback_query(F.data == 'cancel_feedback')
async def cancel_feedback(callback: CallbackQuery, state: FSMContext):
    try:
        message = callback.message
        user_id, user_lang = await get_user_state_data(state)
        current_state = await state.get_state()
        if current_state == FeedbackState.waiting_for_feedback:
            await message.edit_text(
                get_translation("feedback_cancelled", user_lang),
                reply_markup=get_back_kb(user_lang)
            )
            await state.clear()
    except Exception as ex:
        logger.error(ex)

@feedback_router.message(FeedbackState.waiting_for_feedback)
async def process_feedback(message: Message, state: FSMContext, bot):
    try:
        user = message.from_user
        user_lang = user.language_code
        
        # Формируем сообщение для админа
        feedback_text = f"📝 Новый фидбек от пользователя:\n\n"
        feedback_text += f"👤 Имя: {user.full_name}\n"
        feedback_text += f"🆔 ID: {user.id}\n"
        feedback_text += f"📧 Username: @{user.username}\n" if user.username else "📧 Username: не указан\n"
        feedback_text += f"🌐 Язык: {user_lang}\n"
        feedback_text += f"📄 Сообщение:\n{message.text}\n"
        feedback_text += f"\n⏰ Время: {message.date.strftime('%Y-%m-%d %H:%M:%S')}"

        # Отправляем админу
        try:
            for i in ADMIN_ID:
                await bot.send_message(i, feedback_text)
        except Exception as e:
            logger.error(f"Error sending feedback to admin: {str(e)}")
        # Подтверждаем пользователю
        await message.reply(
            get_translation("feedback_thanks", user_lang),
            parse_mode="HTML",
            reply_markup=get_back_kb(user_lang)
        )
        
        await state.clear()
        
    except Exception as ex:
        logger.error(f"Ошибка при отправке фидбека: {ex}")
        await message.reply(get_translation("feedback_error", user_lang))
        await state.clear()

