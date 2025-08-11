import logging

from db.users import add_user, get_user


from aiogram import BaseMiddleware
from typing import Callable, Awaitable, Any
from aiogram.types import Message, TelegramObject, Update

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
                resp = get_user(message.from_user.id)
                if resp.status_code == 404:
                    add_user(
                        message.from_user.id,
                        message.from_user.username,
                        message.from_user.first_name,
                        message.from_user.language_code
                    )
            except Exception as ex:
                logger.error(ex)

        return await handler(event, data)