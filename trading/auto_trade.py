from trading.buy_order import buy_stock
from trading.sell_order import sell_stock

from trading.position_sizing import (
    calculate_position_size
)

from risk.stop_loss import (
    calculate_stop_loss
)

from risk.take_profit import (
    calculate_take_profit
)

from risk.risk_manager import (
    advanced_risk_check
)


def execute_trade(decision):

    symbol = "ABB"
    price = 10

    capital = 1000
    risk_percent = 1

    stop_loss = calculate_stop_loss(
        price
    )

    take_profit = calculate_take_profit(
        price
    )

    quantity = calculate_position_size(
        capital,
        risk_percent,
        price,
        stop_loss
    )

    position_value = (
        quantity * price
    )

    risk_check = (
        advanced_risk_check(
            capital,
            position_value,
            0
        )
    )

    if not risk_check:

        return (
            "Risk yoxlamasından keçmədi."
        )

    if decision == "BUY":

        buy_stock(
            symbol,
            quantity,
            price
        )

        print(
            f"Stop Loss: {stop_loss}"
        )

        print(
            f"Take Profit: {take_profit}"
        )

        return (
            "BUY əməliyyatı icra edildi."
        )

    if decision == "SELL":

        sell_stock(
            symbol,
            1,
            price
        )

        return (
            "SELL əməliyyatı icra edildi."
        )

    return "Əməliyyat yoxdur."