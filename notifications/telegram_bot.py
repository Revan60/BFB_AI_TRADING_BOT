import requests

from config import (
    TELEGRAM_ENABLED,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID
)


def send_telegram_message(message):

    if not TELEGRAM_ENABLED:
        return False

    url = (
        f"https://api.telegram.org/bot"
        f"{TELEGRAM_BOT_TOKEN}"
        f"/sendMessage"
    )

    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    try:

        response = requests.post(
            url,
            json=data,
            timeout=10
        )

        return response.ok

    except Exception as error:

        print(
            f"Telegram Error: {error}"
        )

        return False