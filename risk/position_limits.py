MAX_POSITION_PERCENT = 30.0


def get_max_position_percent():
    """
    Bir mövqeyə ayrılacaq
    maksimum kapital faizi.
    """

    return MAX_POSITION_PERCENT


def check_position_limit(
    capital,
    position_value
):
    """
    Mövqe limiti yoxlanılır.
    """

    limit_value = (
        capital *
        MAX_POSITION_PERCENT / 100
    )

    return (
        position_value <= limit_value
    )