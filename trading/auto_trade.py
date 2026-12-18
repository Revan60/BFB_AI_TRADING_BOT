from config import MAX_POSITION_SIZE
from trading.buy_order import buy_stock
from trading.sell_order import sell_stock
from trading.position_sizing import calculate_position_size
from trading.portfolio import calculate_position_value, get_portfolio_summary
from trading.order_manager import (
    create_order,
    update_order_status,
    calculate_commission,
    calculate_leg_commission,
    calculate_round_trip_commission,
    calculate_risk_reward,
    calculate_net_rr,
    get_commission_params,
)
from database.account import get_full_account_state
from risk.stop_loss import calculate_stop_loss
from risk.take_profit import calculate_take_profit
from risk.market_safety import market_safety_check
from risk.risk_manager import advanced_risk_check, check_risk_lock
from logs.logger import write_log
from database.db import log_system_event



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
        log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Risk Kilidi Aktivdir, BUY bloklandı.")
        return "Risk Kilidi Aktivdir. BUY əməliyyatı bloklandı."

    if decision == "BUY":
        if symbol in owned_map:
            write_log(f"AUTO TRADE BUY SKIPPED - ALREADY OWNED - {symbol}")
            log_system_event("INFO", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Səhm artıq portfeldə mövcuddur.")
            return "Portfeldə artıq mövcuddur."

        if not market_safety_check(current_price, previous_price):
            write_log(f"AUTO TRADE BLOCKED - MARKET SAFETY - {symbol}")
            log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Bazar təhlükəsizlik filtri.")
            return "Market Safety Block"

        stop_loss = calculate_stop_loss(current_price)
        take_profit = calculate_take_profit(current_price)

        commission_params = get_commission_params()
        min_net_rr = commission_params["min_net_rr"]
        gross_rr = calculate_risk_reward(current_price, stop_loss, take_profit)
        if gross_rr < min_net_rr:
            write_log(
                f"AUTO TRADE BLOCKED - GROSS R:R {gross_rr} < {min_net_rr} - {symbol}"
            )
            log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Gross R:R ({gross_rr:.2f}) < Minimum ({min_net_rr:.2f}).")
            return (
                f"Net R:R filtri: Gross R:R {gross_rr:.2f} < {min_net_rr:.2f} "
                f"olduğuna görə alış bloklandı."
            )

        quantity = calculate_position_size(capital, 1, current_price, stop_loss)

        # Bir səhmə maksimum yatırım limiti (100 AZN)
        max_qty_by_limit = int(MAX_POSITION_SIZE // current_price)
        if max_qty_by_limit < 1 and current_price <= MAX_POSITION_SIZE:
            max_qty_by_limit = 1
        quantity = min(quantity, max_qty_by_limit)

        if quantity <= 0:
            log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Mövqe limiti (100 AZN) alışa imkan vermir.")
            return "Mövqe limiti (100 AZN) alışa imkan vermir."

        position_value = quantity * current_price
        entry_commission = calculate_leg_commission(position_value)
        round_trip_commission = calculate_round_trip_commission(
            position_value, take_profit * quantity
        )
        net_rr = calculate_net_rr(
            current_price, stop_loss, take_profit,
            quantity=quantity, round_trip_commission=round_trip_commission,
        )

        if not advanced_risk_check(
            capital, position_value, 0,
            entry_price=current_price, stop_loss=stop_loss,
            take_profit=take_profit, quantity=quantity,
            round_trip_commission=round_trip_commission,
            net_rr=net_rr, min_net_rr=min_net_rr,
        ):
            write_log(
                f"AUTO TRADE BLOCKED - RISK CHECK / NET R:R {net_rr} < {min_net_rr} - {symbol}"
            )
            log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Net R:R ({net_rr:.2f} < {min_net_rr:.2f}) və ya risk limiti.")
            return (
                f"Net R:R filtri keçilmədi (Net R:R={net_rr:.2f} < {min_net_rr:.2f}). "
                f"Komissiya (round-trip): {round_trip_commission:.4f} AZN."
            )

        if balance < (position_value + entry_commission):
            log_system_event("WARNING", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | Balans kifayət etmir.")
            return "Balans (komissiya daxil) kifayət etmir."

        order_id = create_order(
            symbol, "BUY", quantity, current_price, reason=reason,
            commission=entry_commission, gross_rr=gross_rr, net_rr=net_rr,
        )
        result = buy_stock(symbol, quantity, current_price)

        if not result:
            update_order_status(order_id, "FAILED", "buy_stock icra olunmadı.")
            write_log(f"AUTO TRADE BUY FAILED - {symbol}")
            log_system_event("ERROR", "AUTO_TRADE", f"BUY_BLOCKED | {symbol} | buy_stock icra olunmadı.")
            return "BUY əməliyyatı bloklandı."

        update_order_status(
            order_id, "FILLED",
            f"StopLoss={stop_loss}, TakeProfit={take_profit}, "
            f"Commission={entry_commission}, RoundTripCommission={round_trip_commission}, "
            f"GrossRR={gross_rr}, NetRR={net_rr}",
        )
        write_log(f"AUTO TRADE BUY EXECUTED - {symbol} | Qty={quantity} | Price={current_price}")
        log_system_event("INFO", "AUTO_TRADE", f"BUY_EXECUTED | {symbol} | Qty={quantity} | Price={current_price} AZN | Commission={entry_commission:.4f} AZN")
        return (
            f"BUY əməliyyatı icra edildi ({quantity} lot @ {current_price} AZN). "
            f"Komissiya: {entry_commission:.4f} AZN (round-trip {round_trip_commission:.4f} AZN), "
            f"Gross R:R={gross_rr:.2f}, Net R:R={net_rr:.2f}."
        )

    if decision == "SELL":
        if symbol not in owned_map:
            write_log(f"AUTO TRADE SELL SKIPPED - NOT IN PORTFOLIO - {symbol}")
            log_system_event("INFO", "AUTO_TRADE", f"SELL_BLOCKED | {symbol} | Səhm portfeldə yoxdur.")
            return "Portfeldə yoxdur."

        sell_qty = owned_map[symbol]
        avg_price = next((row[2] for row in portfolio if row[0] == symbol), current_price)
        entry_commission_sell = calculate_leg_commission(avg_price * sell_qty)
        exit_commission_sell = calculate_leg_commission(current_price * sell_qty)
        round_trip_sell = round(entry_commission_sell + exit_commission_sell, 4)
        sl_sell = calculate_stop_loss(avg_price)
        tp_sell = calculate_take_profit(avg_price)
        gross_rr_sell = calculate_risk_reward(avg_price, sl_sell, tp_sell)
        net_rr_sell = calculate_net_rr(
            avg_price, sl_sell, tp_sell,
            quantity=sell_qty, round_trip_commission=round_trip_sell,
        )
        order_id = create_order(
            symbol, "SELL", sell_qty, current_price, reason=reason,
            commission=exit_commission_sell, gross_rr=gross_rr_sell, net_rr=net_rr_sell,
        )
        result = sell_stock(symbol, sell_qty, current_price)

        if result is False:
            update_order_status(order_id, "FAILED", "sell_stock icra olunmadı.")
            write_log(f"AUTO TRADE SELL FAILED - {symbol}")
            log_system_event("ERROR", "AUTO_TRADE", f"SELL_BLOCKED | {symbol} | sell_stock icra olunmadı.")
            return "SELL əməliyyatı bloklandı."

        update_order_status(
            order_id, "FILLED",
            f"Mövqe bağlandı. Commission={exit_commission_sell}, "
            f"RoundTripCommission={round_trip_sell}, GrossRR={gross_rr_sell}, NetRR={net_rr_sell}",
        )
        write_log(f"AUTO TRADE SELL EXECUTED - {symbol} | Qty={sell_qty} | Price={current_price}")
        log_system_event("INFO", "AUTO_TRADE", f"SELL_EXECUTED | {symbol} | Qty={sell_qty} | Price={current_price} AZN | Commission={exit_commission_sell:.4f} AZN")
        return (
            f"SELL əməliyyatı icra edildi ({sell_qty} lot @ {current_price} AZN). "
            f"Komissiya: {exit_commission_sell:.4f} AZN (round-trip {round_trip_sell:.4f} AZN), "
            f"Net R:R={net_rr_sell:.2f}."
        )

    return "Əməliyyat yoxdur."
