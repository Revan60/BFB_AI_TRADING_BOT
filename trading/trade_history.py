import os
from datetime import datetime

HISTORY_FILE = "data/trade_history.txt"


def record_trade(
    action,
    symbol,
    quantity,
    price
):
    os.makedirs(
        "data",
        exist_ok=True
    )

    with open(
        HISTORY_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{datetime.now()} | "
            f"{action} | "
            f"{symbol} | "
            f"{quantity} | "
            f"{price}\n"
        )


def show_history():

    if not os.path.exists(
        HISTORY_FILE
    ):
        print(
            "Əməliyyat tarixçəsi boşdur."
        )
        return

    with open(
        HISTORY_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        print(
            file.read()
        )


def get_trade_count():

    if not os.path.exists(
        HISTORY_FILE
    ):
        return 0

    with open(
        HISTORY_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return len(
            file.readlines()
        )


def get_buy_count():

    if not os.path.exists(
        HISTORY_FILE
    ):
        return 0

    count = 0

    with open(
        HISTORY_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if "| BUY |" in line:
                count += 1

    return count


def get_sell_count():

    if not os.path.exists(
        HISTORY_FILE
    ):
        return 0

    count = 0

    with open(
        HISTORY_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if "| SELL |" in line:
                count += 1

    return count
