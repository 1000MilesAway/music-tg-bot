# music-bot

Telegram-бот, который по ссылке на трек или альбом собирает мультиссылку на этот же релиз
во всех стриминговых сервисах и отдаёт её кнопками в чате.

Умеет:

- принять ссылку на трек или альбом;
- принять название трека текстом и найти его сам;
- принять голосовое сообщение и распознать трек через Shazam;
- отдать мультиссылку и отдельную веб-страницу для пересылки вне Telegram;
- дать выбрать площадки, по которым ищет (настройки в меню);
- работать на 14 языках;
- продавать подписку через YooKassa и считать бесплатные запросы;
- принимать фидбек и пересылать его админам.

## Стек

Python 3.10, aiogram 3, requests, shazamio, yookassa, python-dotenv.

## Структура

```
main.py              точка входа, роутеры aiogram
handlers/            search, invoice, menu, settings, language, referal, feedback, admin
db/                  клиент к API бэкенда (пользователи, логи, планы)
utils/               настройки, phrases (локализация), state_manager, search_api
```

Бот не держит свою базу: всё состояние и платежи живут в music-api, бот только зовёт его эндпоинты.
Middleware в utils/register.py поднимает пользователя до хендлера и сохраняет изменения после него.

## Запуск

```bash
cp .env.example .env      # заполнить TG_TOKEN и адрес API
pip install -r requirements.txt
python main.py
```

Или в составе общего стека: `docker compose up -d music-bot` из каталога с music-api.

## Конфиг

| Переменная | Что это |
|---|---|
| `TG_TOKEN` | токен бота от BotFather |
| `BOT_USERNAME` | username бота без @, нужен для инвайт-ссылок |
| `ADMIN_ID` | Telegram id админов через запятую |
| `API_URL` | базовый адрес music-api |
| `API_ACCESS_TOKEN` | токен для запросов в API |
| `IS_PROD` | в проде адрес API берётся как http://music-api:8000 |
| `PROXY_URL` | локальный прокси, если площадки недоступны напрямую |
| `YOOKASSA_ID`, `YOOKASSA_TOKEN` | магазин в YooKassa |

## Связанные репозитории

- [music-api](https://github.com/1000MilesAway/music-api) - бэкенд, который бот вызывает
- [share-service](https://github.com/1000MilesAway/share-service) - веб-страница мультиссылки
