# import logging

# from db.users import add_user, get_user


# from aiogram import BaseMiddleware
# from typing import Callable, Awaitable, Any
# from aiogram.types import Message, TelegramObject, Update
# from handlers.feedback import leave_feedback_cmd
# from aiogram.fsm.context import FSMContext

# logger = logging.getLogger(__name__)

# class UserCheckMiddleware(BaseMiddleware):
#     async def __call__(
#         self,
#         handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
#         event: TelegramObject,
#         data: dict[str, Any]
#     ) -> Any:
#         # Проверяем, что это сообщение (а не callback_query и т.д.)
#         if event.event_type == "message":
#             message = event.message
#             try:
#                 text = message.text
                
#                 state_data = await data["state"].get_data()
#                 user_data = state_data.get("user_data")
                
#                 if user_data is None:
#                     resp = get_user(message.from_user.id)
#                     user_data = resp.json()
                    
                    
#                     if text:
#                         args = text.split(" ")[-1] if text.startswith("/start") else None
#                         if args and args.startswith('ref_'):
#                             referrer_id = int(args[4:]) 
#                         else:
#                             referrer_id = None

#                     if resp.status_code == 404:
#                         user_data = add_user(
#                             message.from_user.id,
#                             message.from_user.username,
#                             message.from_user.first_name,
#                             message.from_user.language_code,
#                             referrer_id
#                         ).json()
#                     else:
#                         await data["state"].update_data(user_data=user_data)
#             except Exception as ex:
#                 logger.error(ex)

#         return await handler(event, data)



import logging
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Awaitable, Any
from aiogram.fsm.context import FSMContext

from db.users import get_user, add_user, update_user

logger = logging.getLogger(__name__)


class UserCheckMiddleware(BaseMiddleware):
    async def _get_user_state(self, data: dict[str, Any]):
        state = data["state"]
        state_data = await state.get_data()
        return state_data.get("user_data")

    async def _set_user_state(self, data: dict[str, Any], user_data: dict[str, Any]):
        state = data["state"]
        await state.update_data(user_data=user_data)
    
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        tg_user = getattr(event.event, "from_user", None)
        if tg_user is None:
            return await handler(event, data)

        try:
            # ---------------------------
            # BEFORE handler → load user
            # ---------------------------

            user_data = await self._get_user_state(data)

            if user_data is None:
                user_id = tg_user.id

                resp = get_user(user_id)
                if resp.status_code == 404:
                    user_data = add_user(
                        user_id=user_id,
                        username=tg_user.username,
                        language_code=tg_user.language_code,
                    ).json()
                else:
                    user_data = resp.json()

                    # TG fields sync
                    updated = {}
                    tg_fields = {
                        "username": tg_user.username,
                    }

                    for field, value in tg_fields.items():
                        if user_data.get(field) != value:
                            updated[field] = value

                    if updated:
                        user_data = update_user(user_data["id"], updated).json()

                await self._set_user_state(data, user_data)

            # Create snapshot
            before = dict(user_data)

            # ---------------------------
            # CALL HANDLER
            # ---------------------------
            result = await handler(event, data)

            # ---------------------------
            # AFTER handler → detect changes
            # ---------------------------
            after = await self._get_user_state(data)

            if after and after != before:
                # Only changed fields
                diff = {
                    k: v
                    for k, v in after.items()
                    if before.get(k) != v
                }

                if diff:
                    update_user(after["tg_id"], diff)
            return result
        except Exception as e:
            logger.error(f"UserCheckMiddleware Error: {e}")

        