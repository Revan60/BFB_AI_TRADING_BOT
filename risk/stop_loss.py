from config import (
    DEFAULT_STOP_LOSS
)


def calculate_stop_loss(
    entry_price,
    percent=DEFAULT_STOP_LOSS
):
    """
    Stop Loss hesablayır.
    """

    stop_price = (
        entry_price *
        (1 - percent / 100)
    )

    return round(
        stop_price,
        2
    )