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