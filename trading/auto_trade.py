from trading.buy_order import buy_stock
from trading.sell_order import sell_stock


def execute_trade(decision):

    if decision == "BUY":

        buy_stock(
            "ABB",
            1,
            10
        )

        return "BUY əməliyyatı icra edildi."

    if decision == "SELL":

        sell_stock(
            "ABB",
            1,
            10
        )

        return "SELL əməliyyatı icra edildi."

    return "Əməliyyat yoxdur."