import logging
import asyncio
from urllib.parse import urlparse

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from yookassa import Configuration, Payment

from utils.phrases import get_translation
from utils.payment import create_payment
from db.users import get_user, get_user_sub, get_plans
from utils.settings import YOOKASSA_ID, YOOKASSA_TOKEN

Configuration.account_id = YOOKASSA_ID
Configuration.secret_key = YOOKASSA_TOKEN

logger = logging.getLogger(__name__)
invoice_router = Router()

class PaymentState(StatesGroup):
    waiting_for_payment = State()
    checking_payment = State()

def get_invoice_kb(plans, user_lang):  
    # builder = InlineKeyboardBuilder()  
    buttons = []
    for plan in plans:
        if 1:# user_lang == "ru": Вернуть обратно
            if plan["amount"] == 1:
                text = "месяц"
            elif plan["amount"] in [2,3,4]:
                text = "месяца"
            else:
                text = "месяцев"
            text += f" | {plan['total_price']} руб."
        else:
            text = "month" if plan["amount"] == 1 else "months"
            text += f" | {plan['total_price']} RUB"
        buttons.append([InlineKeyboardButton(text=f"{plan['amount']} {text}", callback_data=f"buy_{plan['id']}_button")])
    buttons.append([InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")])
  
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb
def get_back_kb(user_lang):  
    buttons = []

    buttons.append([InlineKeyboardButton(text=get_translation("back_button", user_lang), callback_data="menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    return kb

def get_payment_kb(url, user_lang):  
    builder = InlineKeyboardBuilder()

    builder.button(text=get_translation("payment_button", user_lang), url=url)  
    builder.button(text=get_translation("cancel_button", user_lang), callback_data="cancel_payment")
  
    return builder.as_markup()

def get_cancel_kb(user_lang):
    builder = InlineKeyboardBuilder()  
    builder.button(text=get_translation("back_button", user_lang), callback_data="menu")
    return builder.as_markup()


@invoice_router.callback_query(F.data == "buy")  
async def custom_order_form(update: CallbackQuery, state: FSMContext):
    try:
        message = update.message
        
        user_data = get_user(message.chat.id).json()
        await state.update_data(user_data=user_data)
        user_lang = user_data["lang"]
        sub = user_data["sub_id"]
        
        if sub == 1:
            plans = get_plans()            
            await message.edit_text(text=get_translation("invoice_prompt", user_lang), reply_markup=get_invoice_kb(plans, user_lang))
        else:
            await message.edit_text(get_translation("already_vip", user_lang), reply_markup=get_back_kb(user_lang))
        
    except Exception as ex:
        logger.error(ex)

@invoice_router.callback_query(F.data.regexp(r"^buy_(.+)_button$"))
async def payment(callback: CallbackQuery, state: FSMContext):
    try:
        state_data = await state.get_data()
        user_data = state_data.get("user_data")
        user_lang = user_data["lang"]
        plan_id = callback.data.split("_")[1]


        payment_url = create_payment(int(plan_id), callback.from_user.id)
        payment_id = urlparse(payment_url).query.split("=")[-1]

        # await callback.message.delete()
        await callback.message.edit_text(text=get_translation("proceed_payment_prompt", user_lang), reply_markup=get_payment_kb(payment_url, user_lang))

        await state.update_data(payment_id=payment_id)
        # await state.set_state(PaymentState.checking_payment)
        

        while True:
            await asyncio.sleep(5)
            payment = Payment.find_one(payment_id)
            
            if payment.status == "succeeded":
                await callback.message.edit_text(text=get_translation("success_payment_prompt", user_lang), reply_markup=get_cancel_kb(user_lang))
                await callback.answer()
    except Exception as ex:
        logger.error(ex)

# @invoice_router.message(PaymentState.checking_payment)
# async def check_payment(message: Message, state: FSMContext):
#     try:
#         state_data = await state.get_data()
#         user_data = state_data.get("user_data")
#         user_lang = user_data["lang"]
        
#         sub, sub_time = get_user_sub(message.from_user.id) 
        
#         if sub > 1:
#             # Обновляем статус пользователя
#             await message.answer(get_translation("payment_success", user_lang))
#             await state.clear()
            
#     except Exception as ex:
#         logger.error(ex)
#         await message.answer(get_translation("payment_check_error", user_lang))
#         await state.clear()


# @invoice_router.callback_query(F.data == "cancel_invoice")
# async def cancel_order(callback: CallbackQuery, state: FSMContext):
#     try:
#         state_data = await state.get_data()
#         user_data = state_data.get("user_data")
#         user_lang = user_data["lang"]
        

#         # await callback.message.delete()
#         await callback.message.edit_text("Canceled", reply_markup=get_cancel_kb(user_lang))
#     except Exception as ex:
#         logger.error(ex)

@invoice_router.callback_query(F.data == "cancel_payment")
async def cancel_payment(callback: CallbackQuery, state: FSMContext):
    try:
        state_data = await state.get_data()
        user_data = state_data.get("user_data")
        user_lang = user_data["lang"]

        # await callback.message.delete()
        await callback.message.edit_text("Canceled", reply_markup=get_cancel_kb(user_lang))
    except Exception as ex:
        logger.error(ex)

# @invoice_router.message(Payment.waiting_for_payment)
# async def custom_order_process(message: Message, state: FSMContext):
#     user_request = message.text
#     user_info = f"{message.from_user.full_name} (@{message.from_user.username})"
#     user_lang = message.from_user.language_code
    
#     print(f"Новый индивидуальный заказ от {user_info}:\n\n{user_request}")

#     # Отвечаем пользователю
#     await message.reply(get_translation("order_thanks", user_lang))

#     # Выходим из состояния
#     await state.clear()   

    
@invoice_router.message(F.successful_payment)
async def success_payment_handler(message: Message):
    try:
        # update_user_to_vip(message.from_user.id, "vip")
        print("UPDATING USER")
        await message.answer(text="🥳Спасибо за вашу поддержку!🤗")
    except Exception as ex:
        logger.error(ex)