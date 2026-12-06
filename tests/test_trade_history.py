from trading.trade_history import (
    record_trade,
    show_history
)

record_trade(
    "BUY",
    "ABB",
    10,
    12
)

record_trade(
    "SELL",
    "ABB",
    10,
    14
)

show_history()