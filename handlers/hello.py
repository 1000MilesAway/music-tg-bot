import logging

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

# from utils.register import register_handlers
from utils.phrases import get_translation
from handlers.feedback import FeedbackState, get_cancel_kb
from utils.state_manager import get_user_state_data

logger = logging.getLogger(__name__)

hello_router = Router()

@hello_router.message(Command(commands=["start", "help"]))
async def send_welcome(message: Message, state: FSMContext):
    try:
        user_id, user_lang = await get_user_state_data(state)
        if user_lang is None:
            user_lang = message.from_user.language_code

        text = message.text
        args = text.split(" ")[-1] if text.startswith("/start") else None
        if args.startswith("feedback"):
            # Извлекаем ID товара из аргумента
            await message.reply(get_translation("feedback_prompt", user_lang), parse_mode="HTML", reply_markup=get_cancel_kb(user_lang))
            await state.set_state(FeedbackState.waiting_for_feedback)
            return

        await message.reply(get_translation("hello_prompt", user_lang), parse_mode="HTML")
    except Exception as ex:
        logger.error(ex)
