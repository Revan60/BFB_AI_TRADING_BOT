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

from risk.market_safety import (
    market_safety_check
)

from risk.risk_manager import (
    advanced_risk_check
)


def execute_trade(decision):

    symbol = "ABB"

    # Demo qiymətləri
    current_price = 10
    previous_price = 9.8

    capital = 1000
    risk_percent = 1

    # Market Safety Layer
    market_safe = market_safety_check(
        current_price,
        previous_price
    )

    if not market_safe:

        return (
            "Market Safety Block"
        )

    stop_loss = calculate_stop_loss(
        current_price
    )

    take_profit = calculate_take_profit(
        current_price
    )

    quantity = calculate_position_size(
        capital,
        risk_percent,
        current_price,
        stop_loss
    )

    position_value = (
        quantity *
        current_price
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

        result = buy_stock(
            symbol,
            quantity,
            current_price
        )

        if not result:

            return (
                "BUY əməliyyatı bloklandı."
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

        result = sell_stock(
            symbol,
            1,
            current_price
        )

        if result is False:

            return (
                "SELL əməliyyatı bloklandı."
            )

        return (
            "SELL əməliyyatı icra edildi."
        )

    return "Əməliyyat yoxdur."