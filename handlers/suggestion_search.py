from aiogram import Bot, Dispatcher, types
from aiogram import F, Router
import logging
import os
import requests

import requests
from urllib.parse import quote
import re
from aiogram.fsm.context import FSMContext
from utils.state_manager import get_user_state_data


suggestion_router = Router()

# Обработка inline-запроса
@suggestion_router.inline_query()
async def inline_query_handler(query: types.InlineQuery, state: FSMContext):
    user_id, user_lang = await get_user_state_data(state)
    text = query.query.strip()  # то, что написал юзер после @бот
    results = []

    if not text:
        # Если ничего не ввёл, можно подсказать "введите название"
        results.append(
            types.InlineQueryResultArticle(
                id="empty",
                title="Введите название трека",
                input_message_content=types.InputTextMessageContent(
                    message_text="🎵 Введите название трека"
                )
            )
        )
    else:
        # Здесь должен быть твой поиск по БД или API
        # Для примера — сделаем 3 "фейковых" результата
        
        tracks = search_track(text) 
        # tracks = [f"{text} — Artist {i}" for i in range(1, 4)]

        for i, track in enumerate(tracks):
            results.append(
                types.InlineQueryResultArticle(
                    id=str(i),
                    title=track["title"],
                    description=track["artist"],
                    thumbnail_url=track["img"],
                    input_message_content=types.InputTextMessageContent(
                        message_text=track["url"]
                    )
                )
            )
    
    await query.answer(results, cache_time=1)  # cache_time=1 для "реального времени"



_proxy = os.getenv("PROXY_URL", "").strip()
proxies = {"http": _proxy, "https": _proxy} if _proxy else None

def search_track(query: str):
    try:
        query = quote(query)
        
        params = {
            "q": query,
            "order": "RANKING" 
        }
        
        resp = requests.get(url=f"https://api.deezer.com/search", params=params, proxies=proxies)
        resp.raise_for_status()
        data = resp.json()
        
        tracks = data.get('data', [])
        if not tracks:
            return None
        
        
        result = []
        
        for track in tracks:
            result.append({
                "url": track["link"],
                "title": track["title"],
                "img": track["album"]["cover_small"],
                "artist": track["artist"]["name"]
            })
            
        return result
    
    except requests.exceptions.RequestException as e:
        print(f"Error searching Deezer tracks: {e}")
        return None