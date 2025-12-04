import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeAllChatAdministrators, BotCommandScopeChat

from handlers.search import chat_router
from handlers.invoice import invoice_router
from handlers.menu import menu_router
from handlers.settings import settings_router
from handlers.admin import admin_router
from handlers.feedback import feedback_router
from handlers.referal import referal_router
# from handlers.hello import hello_router
from handlers.language import language_router
from handlers.suggestion_search import suggestion_router

from utils.settings import TG_TOKEN, ADMIN_ID
from utils.register import UserCheckMiddleware


logger = logging.getLogger(__name__)

dp = Dispatcher()

dp.update.outer_middleware(UserCheckMiddleware()) 

# dp.include_router(hello_router)
dp.include_router(suggestion_router)
dp.include_router(feedback_router)
dp.include_router(menu_router)
dp.include_router(settings_router)
dp.include_router(invoice_router)
dp.include_router(chat_router)
dp.include_router(admin_router)
dp.include_router(referal_router)
dp.include_router(language_router)



async def main():
    commands = [
        BotCommand(command="start", description="Start"),
        BotCommand(command="feedback", description="Leave feedback"),

    ]
    
    bot = Bot(token=TG_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await bot.set_my_commands(commands)

    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    asyncio.run(main())
