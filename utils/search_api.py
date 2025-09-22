import logging
import requests
from shazamio import Shazam

from utils.settings import API_URL, ACCESS_TOKEN

logger = logging.getLogger(__name__)

def api_search(link, id, media_type="track"):
    """Отправляет ссылку в ваш API"""
    response = requests.post(f"{API_URL}/search/{media_type}", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'url': link, 'tg_id': id})
    response.raise_for_status()
    result = response.json()
    if not result:
        raise ModuleNotFoundError
    try:
        if media_type == "track":
            text = f"{result['media_data']['title']}\n{result['media_data']['artists'][0]}"
        elif media_type == "album":
            text = f"{result['media_data']['album']}\n{result['media_data']['artists'][0]}"
        elif media_type == "audio":
            text = f"{result['media_data']['title']}\n{result['media_data']['artists'][0]}"
    except Exception as e:
        logger.error(str(e))
        text = None

    image = result["media_data"]["image"]
    for _, data in result["services_data"].items():
        if data is not None:
            if data["image"]:
                image = data["image"]
                break

    urls = {}
    for srv, data in result["services_data"].items():
        if data:
            urls[srv] = data["url"]
        else:
            urls[srv] = None

    if result["media_data"].get("srv") is not None:
        urls[result['media_data']['srv']] = link
        
    multilink = result["multilink"]
    return urls, text, image, multilink
    

def api_search_custom(link, id):
    """Отправляет ссылку в ваш API"""
    response = requests.post(f"{API_URL}/search/custom", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'url': link, 'tg_id': id})
    response.raise_for_status()
    result = response.json()
    
    multilink = result["multilink"]

    text = f"{result['media_data']['album']}\n{result['media_data']['artists'][0]}"
    image = result["media_data"]["image"]
    for _, data in result["services_data"].items():
        if data is not None:
            if data["image"]:
                image = data["image"]
                break

    urls = {}
    for srv, data in result["services_data"].items():
        if data:
            urls[srv] = data["url"]
        else:
            urls[srv] = None
    # urls[result['media_data']['srv']] = link
    return urls, text, image, multilink


    
async def recognize_audio(filename):
    try:
        shazam = Shazam()
        out = await shazam.recognize_song(filename) # slow and deprecated, don't use this!
        # out = await shazam.recognize(filename)  # rust version, use this!
        return out
    except Exception as e:
        logger.error(str(e))
        
        
async def create_share_link(user_id, data, img):
    response = requests.post(f"{API_URL}/share/create", headers={'Authorization': f'Bearer {ACCESS_TOKEN}'}, json={'urls': data, "img":img, 'tg_id': user_id})
    response.raise_for_status()
    result = response.json()

    return result