from risk.daily_limits import (
    check_daily_loss
)

from risk.position_limits import (
    check_position_limit
)


def calculate_drawdown_limit(total_capital):

    return total_capital * 0.95


def check_risk_lock(
    current_capital,
    limit
):

    if current_capital < limit:

        return True

    return False


def get_risk_status(
    current_capital,
    limit
):

    if current_capital < limit:
        return "LOCKED"

    return "ACTIVE"


def advanced_risk_check(
    capital,
    position_value,
    daily_loss
):

    if check_daily_loss(
        daily_loss
    ):
        return False

    if not check_position_limit(
        capital,
        position_value
    ):
        return False

    return True