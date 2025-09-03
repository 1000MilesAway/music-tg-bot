translations = {
    "en": {
        "hello_prompt": 
'''<b>Hi! I can translate music links for you.</b>
Just send me a link from Spotify, Apple Music, Yandex Wave, Deezer, or YouTube — and I’ll reply with matching links to the other platforms.''',
        "menu_prompt": "Welcome! Click the button:",
        "invoice_prompt": "Select plan",
        "settings_prompt": "Select the services where I will search for",
        "proceed_payment_prompt": "Follow the link to pay",
        "success_payment_prompt": "Success paymnet",
        "quota_exceed_prompt": "Bro, you have used your free 30 search requests. From now on I will work for payment. And you can also refer a friend and get n search requests.(To be implemented)",
        

        "back_button": "Back ⏪",
        "cancel_button": "Cancel ❌",
        "payment_button": "Pay",

        "spotify_button": "Spotify",
        "yandex_button":  "Yandex Music",
        "deezer_button": "Deezer",
        "youtube_button": "YouTube Music",
        "apple_button": "Apple Music",
        "amazon_button": "Amazon Music",
        "shazam_button": "Shazam",
        "bandcamp_button": "Bandcamp",
        "soundcloud_button": "Soundcloud",
        "tidal_button": "Tidal",
        "mts_button": "MTS Music",


        "not_found": ": not found",
        "not_found_url": "Not found",
        "invalid_link": "Invalid link format",
        
        "sub_prompt": "Your subscription: ",
        "free": "Free",
        "vip": "VIP",

        "feedback_prompt": "📝 Please write your feedback or suggestion. We appreciate your opinion!",
        "feedback_thanks": "✅ Thank you for your feedback! We will definitely review it.",
        "feedback_cancelled": "❌ Feedback submission cancelled."

    },
    "ru": {
        "hello_prompt": 
'''<b>Привет, я умею переводить ссылки на треки.</b>
Просто пришли мне линк на spotify, apple music, yandex волна, deezer или youtube — я отвечу тебе ссылками на остальные стриминги''',
        "menu_prompt": "Добро пожаловать! Выберите действие:",
        "invoice_prompt": "Выберите подписку",
        "settings_prompt": "Выберите сервисы в которых я буду искать",
        "proceed_payment_prompt": "Пройдите по ссылке чтобы оплатить",
        "success_payment_prompt": "Оплачено успешно",
        "quota_exceed_prompt": "Друг, ты использовал свои бесплатные 30 переводов. С этого момента я буду работать за оплату. А еще ты можешь привести друга и получить n запросов на поиск.(To be implemented)",

        "back_button": "Назад ⏪",
        "cancel_button": "Отмена ❌",
        "payment_button": "Оплатить",

        "spotify_button": "Spotify",
        "yandex_button":  "Яндекс Музыка",
        "deezer_button": "Deezer",
        "youtube_button": "YouTube Music",
        "apple_button": "Apple Music",
        "amazon_button": "Amazon Music",
        "shazam_button": "Shazam",
        "bandcamp_button": "Bandcamp",
        "soundcloud_button": "Soundcloud",
        "tidal_button": "Tidal",
        "mts_button": "МТС Музыка",

        "not_found": ": не найдено",
        "not_found_url": "Не найдено",
        "invalid_link": "Некоректный формат ссылки",
        
        "cancel_prompt": "Отменено",
        
        "sub_prompt": "Ваша подписка: ",
        "free": "Бесплатная",
        "vip": "VIP",

        "feedback_prompt": "📝 Пожалуйста, напишите ваш отзыв или предложение. Мы ценим ваше мнение!",
        "feedback_thanks": "✅ Спасибо за ваш отзыв! Мы обязательно его рассмотрим.",
        "feedback_cancelled": "❌ Отправка фидбека отменена.",
    }
}



def get_translation(key, language_code):
    # Default to English if language is not supported
    lang = language_code if language_code in translations else "en"
    return translations[lang].get(key, key)
