def calculate_stop_loss(
    entry_price,
    percent=5
):
    """
    Stop Loss hesablayır.
    Default: 5%
    """

    stop_price = entry_price * (
        1 - percent / 100
    )

    return round(stop_price, 2)