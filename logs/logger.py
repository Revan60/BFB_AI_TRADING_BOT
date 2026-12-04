from datetime import datetime


def write_log(message):
    with open("logs/bot.log", "a", encoding="utf-8") as file:
        current_time = datetime.now()

        file.write(
            f"[{current_time}] {message}\n"
        )