import requests
from django.conf import settings


def send_telegram_message(chat_id: str, message: str) -> None:
    """Отправляет текстовое сообщение пользователю в Telegram."""
    url = f"https://telegram.org{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": chat_id,
        "text": message,
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
