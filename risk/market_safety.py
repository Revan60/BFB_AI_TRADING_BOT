def validate_market_data(price):

    if price is None:
        return False

    if price <= 0:
        return False

    if price > 100000:
        return False

    return True
def validate_price_change(
    old_price,
    new_price
):
    """
    Ani qiymət sıçrayışlarını yoxlayır.
    """

    if old_price <= 0:
        return False

    change_percent = abs(
        (new_price - old_price)
        / old_price
    ) * 100

    if change_percent > 25:
        return False

    return True
def market_safety_check(
    current_price,
    previous_price
):

    if not validate_market_data(
        current_price
    ):
        return False

    if not validate_price_change(
        previous_price,
        current_price
    ):
        return False

    return True