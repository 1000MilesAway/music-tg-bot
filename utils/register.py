import logging

from db.users import add_user, get_user


from aiogram import BaseMiddleware
from typing import Callable, Awaitable, Any
from aiogram.types import Message, TelegramObject, Update
from handlers.feedback import leave_feedback_cmd
from aiogram.fsm.context import FSMContext

logger = logging.getLogger(__name__)

class UserCheckMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # Проверяем, что это сообщение (а не callback_query и т.д.)
        if event.event_type == "message":
            message = event.message
            try:
                text = message.text
                if text:
                    args = text.split(" ")[-1] if text.startswith("/start") else None
                    if args and args.startswith('ref_'):
                        referrer_id = int(args[4:]) 
                    else:
                        referrer_id = None
                    
                resp = get_user(message.from_user.id)
                # resp = get_user(1337)

                if resp.status_code == 404:
                    add_user(
                        message.from_user.id,
                        message.from_user.username,
                        message.from_user.first_name,
                        message.from_user.language_code,
                        referrer_id
                    )
            except Exception as ex:
                logger.error(ex)

        return await handler(event, data)