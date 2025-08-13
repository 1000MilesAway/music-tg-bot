import logging

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton
import io
import csv
from datetime import datetime, timedelta
from aiogram.types import Message, FSInputFile, BufferedInputFile
# from utils.ai import ai_request
from utils.phrases import get_translation
# from db.users import add_user
# from db.users import get_user_sub
from db.admin import get_daily_log

import os
logger = logging.getLogger(__name__)


admin_router = Router()


# @admin_router.message(Command(commands=["daily_log"]))
# async def send_welcome(message: Message):
#     try:
#         user_lang = message.from_user.language_code
#         logs_data = get_daily_log().json()

#         temp_file_path = 'output_data.csv'
#         with open(temp_file_path, mode='w', newline='') as csv_file:

#             writer = csv.writer(csv_file, delimiter=';')
#             headers = logs_data[0].keys()
#             writer.writerow(headers)
#             for log in logs_data:
#                 writer.writerow(log.values())
    
        
#         result = FSInputFile(path=temp_file_path, filename=f"logs.csv")
#         # Отправляем файл
#         await message.answer_document(document=result, caption="Daily logs in CSV format")
#         # os.remove(temp_file_path)
#     except Exception as ex:
#         logger.error(ex)
        
@admin_router.message(Command(commands=["daily_log"]))
async def send_welcome(message: Message):
    try:
        user_lang = message.from_user.language_code
        logs_data = get_daily_log().json()

        # Создаем буфер в памяти
        buffer = io.StringIO()
        
        # Записываем CSV в буфер
        writer = csv.writer(buffer, delimiter=';')
        headers = logs_data[0].keys()
        writer.writerow(headers)
        for log in logs_data:
            writer.writerow(log.values())
        
        # Перемещаем указатель в начало буфера
        buffer.seek(0)
        
        # Создаем BytesIO из StringIO (если нужен именно bytes)
        csv_bytes = io.BytesIO(buffer.getvalue().encode('utf-8'))
        
        # Отправляем файл из буфера
        await message.answer_document(
            document=BufferedInputFile(
                file=csv_bytes.getvalue(),
                filename="logs.csv"
            ),
            caption="Daily logs in CSV format"
        )
        
    except Exception as ex:
        logger.error(ex)