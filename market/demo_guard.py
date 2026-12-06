DEMO_REQUIRED_HOURS = 48


def is_demo_mode(
    trading_mode
):
    return (
        trading_mode
        == "DEMO"
    )


def can_enable_real_trading(
    demo_hours,
    win_rate,
    profit
):
    """
    Real trading üçün minimum şərtlər.
    """

    if demo_hours < (
        DEMO_REQUIRED_HOURS
    ):
        return False

    if win_rate < 55:
        return False

    if profit <= 0:
        return False

    return True