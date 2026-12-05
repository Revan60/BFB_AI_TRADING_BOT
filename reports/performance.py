def calculate_profit(
    current_capital,
    initial_capital
):

    return current_capital - initial_capital


def calculate_profit_percent(
    current_capital,
    initial_capital
):

    profit = current_capital - initial_capital

    return (
        profit /
        initial_capital
    ) * 100