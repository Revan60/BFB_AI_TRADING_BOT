from config import (
    DEFAULT_TAKE_PROFIT
)


def calculate_take_profit(
    entry_price,
    percent=DEFAULT_TAKE_PROFIT
):
    """
    Take Profit hesablayır.
    """

    target_price = (
        entry_price *
        (1 + percent / 100)
    )

    return round(
        target_price,
        2
    )