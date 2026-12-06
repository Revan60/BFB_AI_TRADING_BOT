def calculate_take_profit(
    entry_price,
    percent=20
):
    """
    Take Profit hesablayır.
    Default: 20%
    """

    target_price = entry_price * (
        1 + percent / 100
    )

    return round(target_price, 2)