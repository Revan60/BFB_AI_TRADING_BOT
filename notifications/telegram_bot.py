import requests

from config import (
    TELEGRAM_ENABLED,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID
)

from logs.logger import (
    write_log
)


def send_telegram_message(message):

    if not TELEGRAM_ENABLED:

        write_log(
            "TELEGRAM DISABLED"
        )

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

        if response.ok:

            write_log(
                "TELEGRAM MESSAGE SENT"
            )

        else:

            write_log(
                f"TELEGRAM FAILED "
                f"STATUS {response.status_code}"
            )

        return response.ok

    except Exception as error:

        write_log(
            f"TELEGRAM ERROR: {error}"
        )

        print(
            f"Telegram Error: {error}"
        )

        return False