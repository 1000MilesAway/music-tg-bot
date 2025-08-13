import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeAllChatAdministrators, BotCommandScopeChat

from handlers.search import chat_router
# from handlers.order import order_router
from handlers.invoice import invoice_router
from handlers.menu import menu_router
from handlers.settings import settings_router
from handlers.admin import admin_router
# from handlers.invoice_ton import invoice_ton_router
# from handlers.config.cai_auth import config_router as cai_router
# from handlers.config.set_price import config_router as price_router
# from handlers.config.set_char import config_router as char_router

from utils.settings import TG_TOKEN
from utils.register import UserCheckMiddleware



logger = logging.getLogger(__name__)

dp = Dispatcher()
dp.update.outer_middleware(UserCheckMiddleware()) 

dp.include_router(menu_router)
dp.include_router(settings_router)
# dp.include_router(order_router)
dp.include_router(invoice_router)
# dp.include_router(invoice_ton_router)
# dp.include_router(hello_router)


# dp.include_router(cai_router)
# dp.include_router(price_router)
# dp.include_router(char_router)

dp.include_router(chat_router)
dp.include_router(admin_router)

ADMIN_ID = [***REMOVED***]
#TODO admin commands filter
async def main():
    commands = [
        BotCommand(command="start", description="Start"),
    ]
    
    commands_ru = [
        BotCommand(command="start", description="Начать общение"),
    ]
    
    commands_admin = [
        BotCommand(command="daily_log", description="LOG"),
    ]
    bot = Bot(token=TG_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await bot.set_my_commands(commands, language_code="en")
    await bot.set_my_commands(commands_ru, language_code="ru")
    
    
    commands_admin += commands_ru
    for admin in ADMIN_ID:
        await bot.set_my_commands(commands_admin, scope=BotCommandScopeChat(chat_id=admin))

    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    asyncio.run(main())
