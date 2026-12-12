from config import MAX_POSITION_SIZE
from trading.buy_order import buy_stock
from trading.sell_order import sell_stock
from trading.position_sizing import calculate_position_size
from trading.portfolio import calculate_position_value, get_portfolio_summary
from trading.order_manager import create_order, update_order_status, calculate_commission
from database.account import get_full_account_state
from risk.stop_loss import calculate_stop_loss
from risk.take_profit import calculate_take_profit
from risk.market_safety import market_safety_check
from risk.risk_manager import advanced_risk_check, check_risk_lock
from logs.logger import write_log


def execute_trade(decision, symbol="ABB", current_price=1.0, previous_price=1.0, reason=""):
    """
    AI qərarını təhlükəsizlik və risk filtrlərindən keçirərək icra edir.
    """
    if decision in ("HOLD", "NO DATA", "NO TRADE"):
        write_log(f"AUTO TRADE {decision} - {symbol}")
        return f"Əməliyyat yoxdur ({decision})."

    if current_price <= 0:
        return "Etibarsız qiymət."

    portfolio = get_portfolio_summary()
    owned_map = {row[0]: row[1] for row in portfolio}

    state = get_full_account_state()
    balance = state["balance"]
    portfolio_value = calculate_position_value()
    capital = balance + portfolio_value

    # Dinamik drawdown kilidini yoxla
    if check_risk_lock(capital) and decision == "BUY":
        write_log(f"AUTO TRADE BLOCKED - RISK LOCK - {symbol}")
        return "Risk Kilidi Aktivdir. BUY əməliyyatı bloklandı."

    if decision == "BUY":
        if symbol in owned_map:
            write_log(f"AUTO TRADE BUY SKIPPED - ALREADY OWNED - {symbol}")
            return "Portfeldə artıq mövcuddur."

        if not market_safety_check(current_price, previous_price):
            write_log(f"AUTO TRADE BLOCKED - MARKET SAFETY - {symbol}")
            return "Market Safety Block"

        stop_loss = calculate_stop_loss(current_price)
        take_profit = calculate_take_profit(current_price)

        quantity = calculate_position_size(capital, 1, current_price, stop_loss)

        # Bir səhmə maksimum yatırım limiti (100 AZN)
        max_qty_by_limit = int(MAX_POSITION_SIZE // current_price)
        if max_qty_by_limit < 1 and current_price <= MAX_POSITION_SIZE:
            max_qty_by_limit = 1
        quantity = min(quantity, max_qty_by_limit)

        if quantity <= 0:
            return "Mövqe limiti (100 AZN) alışa imkan vermir."

        position_value = quantity * current_price
        commission = calculate_commission(position_value)

        if not advanced_risk_check(capital, position_value, 0):
            write_log(f"AUTO TRADE BLOCKED - RISK CHECK - {symbol}")
            return "Risk yoxlamasından keçmədi."

        if balance < (position_value + commission):
            return "Balans (komissiya daxil) kifayət etmir."

        order_id = create_order(symbol, "BUY", quantity, current_price, reason=reason)
        result = buy_stock(symbol, quantity, current_price)

        if not result:
            update_order_status(order_id, "FAILED", "buy_stock icra olunmadı.")
            write_log(f"AUTO TRADE BUY FAILED - {symbol}")
            return "BUY əməliyyatı bloklandı."

        update_order_status(order_id, "FILLED", f"StopLoss={stop_loss}, TakeProfit={take_profit}")
        write_log(f"AUTO TRADE BUY EXECUTED - {symbol} | Qty={quantity} | Price={current_price}")
        return f"BUY əməliyyatı icra edildi ({quantity} lot @ {current_price} AZN)."

    if decision == "SELL":
        if symbol not in owned_map:
            write_log(f"AUTO TRADE SELL SKIPPED - NOT IN PORTFOLIO - {symbol}")
            return "Portfeldə yoxdur."

        sell_qty = owned_map[symbol]
        order_id = create_order(symbol, "SELL", sell_qty, current_price, reason=reason)
        result = sell_stock(symbol, sell_qty, current_price)

        if result is False:
            update_order_status(order_id, "FAILED", "sell_stock icra olunmadı.")
            write_log(f"AUTO TRADE SELL FAILED - {symbol}")
            return "SELL əməliyyatı bloklandı."

        update_order_status(order_id, "FILLED", "Mövqe bağlandı.")
        write_log(f"AUTO TRADE SELL EXECUTED - {symbol} | Qty={sell_qty} | Price={current_price}")
        return f"SELL əməliyyatı icra edildi ({sell_qty} lot @ {current_price} AZN)."

    return "Əməliyyat yoxdur."
