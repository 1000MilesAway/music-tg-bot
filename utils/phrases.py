translations = {
    "en": {
        "hello_prompt": 
'''<b>Hi! I can translate music links for you.</b>
Just send me a link from Spotify, Apple Music, Yandex Wave, Deezer, or YouTube — and I’ll reply with matching links to the other platforms.''',
        "invoice_prompt": "Placeholder",

        "cancel_button": "Back ⏪",
        "spotify_button": "Spotify",
        "yandex_button":  "Yandex Music",
        "deezer_button": "Deezer",
        "youtube_button": "YouTube Music",
        "apple_button": "Apple Music",

        "not_found": ": not found",
        
        "sub_prompt": "Your subscription: ",
        "free": "Free",
        "vip": "VIP",
    },
    "ru": {
        "hello_prompt": 
'''<b>Привет, я умею переводить ссылки на треки.</b>
Просто пришли мне линк на spotify, apple music, yandex волна, deezer или youtube — я отвечу тебе ссылками на остальные стриминги''',
        "invoice_prompt": "Placeholder",

        "cancel_button": "Назад ⏪",
        "spotify_button": "Spotify",
        "yandex_button":  "Яндекс Музыка",
        "deezer_button": "Deezer",
        "youtube_button": "YouTube Music",
        "apple_button": "Apple Music",

        "not_found": ": не найдено",

        "cancel_prompt": "Отменено",
        
        "sub_prompt": "Ваша подписка: ",
        "free": "Бесплатная",
        "vip": "VIP",
    }
}

def get_translation(key, language_code):
    # Default to English if language is not supported
    lang = language_code if language_code in translations else "en"
    return translations[lang].get(key, key)