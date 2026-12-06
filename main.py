from config import *

from database.account import get_account_info

from trading.portfolio import (
    calculate_position_value,
    get_portfolio_summary
)

from trading.auto_trade import (
    execute_trade
)

from risk.risk_manager import (
    calculate_drawdown_limit,
    get_risk_status
)

from reports.performance import (
    calculate_profit,
    calculate_profit_percent
)

from indicators.rsi import calculate_rsi
from indicators.ema import calculate_ema
from indicators.macd import calculate_macd

from indicators.strategy import (
    get_strategy_signal
)

from indicators.decision_engine import (
    make_decision
)


# Test qiymətləri
prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]


# İndikatorlar
rsi = calculate_rsi(prices)
ema = calculate_ema(prices)
macd = calculate_macd(prices)

current_price = prices[-1]


signal = get_strategy_signal(
    rsi,
    current_price,
    ema
)


# Hesab məlumatları
balance, trading_mode = get_account_info()

portfolio_value = calculate_position_value()

positions = get_portfolio_summary()

total_capital = (
    balance +
    portfolio_value
)


# Risk sistemi
risk_limit = calculate_drawdown_limit(
    total_capital
)

risk_status = get_risk_status(
    total_capital,
    risk_limit
)


# Decision Engine
decision = make_decision(
    rsi,
    macd,
    risk_status
)


# Auto Trade
trade_result = execute_trade(
    decision
)


# Analitika
profit = calculate_profit(
    total_capital,
    INITIAL_CAPITAL
)

profit_percent = (
    calculate_profit_percent(
        total_capital,
        INITIAL_CAPITAL
    )
)


# Dashboard
print("=" * 50)
print(PROJECT_NAME)
print("=" * 50)

print(
    f"Versiya: {VERSION}"
)

print(
    f"Rejim: {trading_mode}"
)

print(
    f"Balans: {balance} AZN"
)

print(
    f"Portfel Dəyəri: {portfolio_value} AZN"
)

print("\nPORTFEL")

for position in positions:

    symbol = position[0]
    quantity = position[1]
    price = position[2]

    print(
        f"{symbol} | "
        f"{quantity} lot | "
        f"{price} AZN"
    )

print(
    f"\nÜmumi Kapital: "
    f"{total_capital} AZN"
)

print(
    f"Risk Limiti: "
    f"{risk_limit} AZN"
)

print(
    f"Risk Status: "
    f"{risk_status}"
)

print(
    f"Mənfəət: "
    f"{profit:.2f} AZN"
)

print(
    f"Gəlirlilik: "
    f"{profit_percent:.2f}%"
)

print("\nTEXNİKİ ANALİZ")

print(
    f"RSI: {rsi}"
)

print(
    f"EMA: {ema}"
)

print(
    f"MACD: {macd}"
)

print(
    f"RSI Strategiyası: "
    f"{signal}"
)

print(
    f"Decision Engine: "
    f"{decision}"
)

print(
    f"Auto Trade: "
    f"{trade_result}"
)

print(
    "\nBFB AI Trading Bot başladı."
)