from aiogram.fsm.context import FSMContext
from db.users import get_user



async def get_user_state_data(state: FSMContext):
    state_data = await state.get_data()
    user_data = state_data.get("user_data")
    if user_data is None:
        resp = get_user(state.key.user_id)
        if resp.status_code > 200:
            return None
        user_data = resp.json()
        
    
    return user_data["tg_id"], user_data["lang"]


async def get_user_services(state: FSMContext):
    state_data = await state.get_data()
    user_data = state_data.get("user_data")
    
    return user_data["enabled_services"]
    