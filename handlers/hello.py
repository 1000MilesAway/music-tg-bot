import logging

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton

# from utils.ai import ai_request
from utils.register import register_handlers
from utils.phrases import get_translation
# from db.users import add_user
# from db.users import get_user_sub

logger = logging.getLogger(__name__)


hello_router = Router()


# @hello_router.message(Command(commands=["my_channel"]))
# async def send_welcome(message: Message):
#     try:
#         user_lang = message.from_user.language_code
        
#         channel_button = InlineKeyboardMarkup(
#             inline_keyboard=[
#                 [InlineKeyboardButton(text=get_translation("channel_button", user_lang), url="google.com")],
#             ]
#         )
        
#         await message.reply(get_translation("channel_prompt", user_lang), reply_markup=channel_button)
#     except Exception as ex:
#         logger.error(ex)


@hello_router.message(Command(commands=["start", "help"]))
async def send_welcome(message: Message):
    try:
        user_lang = message.from_user.language_code
        register_handlers(message)
        await message.reply(get_translation("hello_prompt", user_lang), parse_mode="HTML")
    except Exception as ex:
        logger.error(ex)
        
        
# @hello_router.message(Command(commands=["my_sub"]))
# async def my_sub(message: Message):
#     try:
#         user_lang = message.from_user.language_code
#         register_handlers(message)
#         sub, _, _ = get_user_sub(message.from_user.id)
#         await message.reply(f"{get_translation('sub_prompt', user_lang)}{get_translation(sub, user_lang)}")
#     except Exception as ex:
#         logger.error(ex)