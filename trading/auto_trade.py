from trading.buy_order import buy_stock
from trading.sell_order import sell_stock

from trading.position_sizing import (
    calculate_position_size
)

from trading.portfolio import (
    calculate_position_value,
    get_portfolio_summary
)

from database.account import (
    get_account_info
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

from logs.logger import (
    write_log
)


def execute_trade(
    decision,
    symbol,
    current_price,
    previous_price
):

    if decision == "HOLD":

        write_log(
            f"AUTO TRADE HOLD - {symbol}"
        )

        return "Əməliyyat yoxdur."

    if decision == "NO DATA":

        write_log(
            f"AUTO TRADE NO DATA - {symbol}"
        )

        return "Əməliyyat yoxdur."

    portfolio = get_portfolio_summary()

    owned_symbols = [
        row[0]
        for row in portfolio
    ]

    if decision == "BUY":

        if symbol in owned_symbols:

            write_log(
                f"AUTO TRADE BUY SKIPPED - ALREADY OWNED - {symbol}"
            )

            return "Portfeldə artıq mövcuddur."

    balance, mode = get_account_info()

    portfolio_value = (
        calculate_position_value()
    )

    capital = (
        balance +
        portfolio_value
    )

    risk_percent = 1

    market_safe = market_safety_check(
        current_price,
        previous_price
    )

    if not market_safe:

        write_log(
            f"AUTO TRADE BLOCKED - MARKET SAFETY - {symbol}"
        )

        return "Market Safety Block"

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

    risk_check = advanced_risk_check(
        capital,
        position_value,
        0
    )

    if not risk_check:

        write_log(
            f"AUTO TRADE BLOCKED - RISK CHECK - {symbol}"
        )

        return "Risk yoxlamasından keçmədi."

    if decision == "BUY":

        write_log(
            f"AUTO TRADE BUY SIGNAL - {symbol}"
        )

        result = buy_stock(
            symbol,
            quantity,
            current_price
        )

        if not result:

            write_log(
                f"AUTO TRADE BUY FAILED - {symbol}"
            )

            return "BUY əməliyyatı bloklandı."

        write_log(
            f"AUTO TRADE BUY EXECUTED - "
            f"{symbol} | "
            f"Price={current_price}"
        )

        print(
            f"Stop Loss: {stop_loss}"
        )

        print(
            f"Take Profit: {take_profit}"
        )

        return "BUY əməliyyatı icra edildi."

    if decision == "SELL":

        if symbol not in owned_symbols:

            write_log(
                f"AUTO TRADE SELL SKIPPED - NOT IN PORTFOLIO - {symbol}"
            )

            return "Portfeldə yoxdur."

        write_log(
            f"AUTO TRADE SELL SIGNAL - {symbol}"
        )

        result = sell_stock(
            symbol,
            1,
            current_price
        )

        if result is False:

            write_log(
                f"AUTO TRADE SELL FAILED - {symbol}"
            )

            return "SELL əməliyyatı bloklandı."

        write_log(
            f"AUTO TRADE SELL EXECUTED - "
            f"{symbol} | "
            f"Price={current_price}"
        )

        return "SELL əməliyyatı icra edildi."

    return "Əməliyyat yoxdur."