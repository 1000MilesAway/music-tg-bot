import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import LabeledPrice, Message, Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from yookassa import Configuration, Payment


# from utils.register import register_handlers
from utils.phrases import get_translation
from utils.payment import create_payment
from db.users import get_user, get_user_sub, get_plans

from urllib.parse import urlparse

Configuration.account_id = 1123694
Configuration.secret_key = "***REMOVED***"

logger = logging.getLogger(__name__)
invoice_router = Router()

class PaymentState(StatesGroup):
    waiting_for_payment = State()
    checking_payment = State()

def get_invoice_kb(plans):  
    builder = InlineKeyboardBuilder()  
    for plan in plans:
        text = "month" if plan["amount"] == 1 else "months"
        builder.button(text=f"{plan['amount']} {text}", callback_data=f"buy_{plan['id']}_button")  
    builder.button(text="Отменить", callback_data="cancel_invoice")
  
    return builder.as_markup()

def get_payment_kb(url):  
    builder = InlineKeyboardBuilder()  

    builder.button(text="Оплатить", url=url)  
    builder.button(text="Отменить", callback_data="cancel_payment")
  
    return builder.as_markup()

def get_cancel_kb():
    builder = InlineKeyboardBuilder()  
    builder.button(text="Назад в меню", callback_data="menu")
    return builder.as_markup()


@invoice_router.message(Command(commands=["invoice"]))
@invoice_router.callback_query(F.data == "buy")  
async def custom_order_form(update: Message | CallbackQuery, state: FSMContext):
    try:
        if isinstance(update, CallbackQuery):
            message = update.message
        else:
            message = update
        sub, sub_time = get_user_sub(message.chat.id) 
        user_lang = message.from_user.language_code

        
        if sub == 1:
            plans = get_plans()            
            await message.edit_text(  
                text="Buy",  
                reply_markup=get_invoice_kb(plans),  
            )
        else:
            await message.reply(get_translation("already_vip", user_lang))
        
    except Exception as ex:
        logger.error(ex)

@invoice_router.callback_query(F.data.regexp(r"^buy_(.+)_button$"))
async def payment(callback: CallbackQuery, state: FSMContext):
    try:
        user_lang = callback.from_user.language_code

        plan_id = callback.data.split("_")[1]


        payment_url = create_payment(int(plan_id), callback.from_user.id)
        payment_id = urlparse(payment_url).query.split("=")[-1]

        # await callback.message.delete()
        await callback.message.edit_text(text=payment_url, reply_markup=get_payment_kb(payment_url))

        await state.update_data(payment_id=payment_id)
        await state.set_state(PaymentState.checking_payment)
        

        while True:
            payment = Payment.find_one(payment_id)
            
            if payment.status == "succeeded":
                await callback.message.edit_text(text="Success", reply_markup=get_cancel_kb())
                await callback.answer()
    except Exception as ex:
        logger.error(ex)

@invoice_router.message(PaymentState.checking_payment)
async def check_payment(message: Message, state: FSMContext):
    try:
        user_data = await state.get_data()
        payment_id = user_data.get("payment_id")
        plan_amount = user_data.get("plan_amount")
        user_lang = message.from_user.language_code
        
        sub, sub_time = get_user_sub(message.from_user.id) 
        
        if sub > 1:
            # Обновляем статус пользователя
            await message.answer(get_translation("payment_success", user_lang))
            await state.clear()
            
    except Exception as ex:
        logger.error(ex)
        await message.answer(get_translation("payment_check_error", user_lang))
        await state.clear()


@invoice_router.callback_query(F.data == "cancel_invoice")
async def cancel_order(callback: CallbackQuery, state: FSMContext):
    try:
        user_lang = callback.from_user.language_code

        # await callback.message.delete()
        await callback.message.edit_text("Canceled", reply_markup=get_cancel_kb())
    except Exception as ex:
        logger.error(ex)

@invoice_router.callback_query(F.data == "cancel_payment")
async def cancel_payment(callback: CallbackQuery, state: FSMContext):
    try:
        user_lang = callback.from_user.language_code
        

        # await callback.message.delete()
        await callback.message.edit_text("Canceled", reply_markup=get_cancel_kb())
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