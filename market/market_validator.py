def validate_price(
    price
):

    if price is None:
        return False

    if price <= 0:
        return False

    return True


def validate_volume(
    volume
):

    if volume is None:
        return False

    if volume < 0:
        return False

    return True