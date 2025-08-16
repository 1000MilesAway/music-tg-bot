import logging

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from utils.register import register_handlers
from utils.phrases import get_translation


logger = logging.getLogger(__name__)

hello_router = Router()

@hello_router.message(Command(commands=["start", "help"]))
async def send_welcome(message: Message):
    try:
        user_lang = message.from_user.language_code
        register_handlers(message)
        await message.reply(get_translation("hello_prompt", user_lang), parse_mode="HTML")
    except Exception as ex:
        logger.error(ex)
