from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import LabeledPrice, Message, Message, CallbackQuery


menu_router = Router()


def get_main_menu_kb() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🛒 Купить", callback_data="buy")],
        [InlineKeyboardButton(text="🔗 Поделиться", callback_data="share")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# Пример обработчика команды /start
@menu_router.message(Command(commands=["start", "help"]))
async def cmd_start(message: types.Message):
    await message.answer(
        "Добро пожаловать! Выберите действие:",
        reply_markup=get_main_menu_kb()
    )

@menu_router.callback_query(F.data == "menu")  
async def menu_callback(callback: CallbackQuery):
    user_id = callback.message.chat.id
    await callback.message.edit_text("Добро пожаловать! Выберите действие:", reply_markup=get_main_menu_kb())

# # Регистрация обработчиков (где-то в основном коде)
# def register_handlers(dp: Dispatcher):
#     dp.message.register(cmd_start, commands=["start"])