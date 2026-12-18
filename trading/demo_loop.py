import time
from database.db import init_database, run_crash_recovery, backup_database, log_system_event
from database.account import get_full_account_state
from data.news_collector import fetch_bfb_news
from intelligence.scanner import scan_market
from trading.auto_trade import execute_trade
from trading.portfolio import sync_positions_table, get_current_capital
from trading.trade_history import get_trade_count, get_buy_count, get_sell_count
from risk.risk_manager import check_risk_lock
from reports.daily_report import generate_daily_report
from logs.logger import write_log


def run_demo_cycle():
    """
    Avtonom ticarət döngüsünün tək bir iterasiyasını icra eder (test və loop üçün).
    """
    fetch_bfb_news()
    market_results = scan_market(use_live_bfb=True)

    # Açıq mövqeləri real qiymətlərlə yenilə
    sync_positions_table()

    # Pik kapital və dinamik drawdown yoxlanışı
    current_capital = get_current_capital()
    is_locked = check_risk_lock(current_capital)

    trade_summaries = []

    for symbol, data in market_results.items():
        decision = data.get("decision", "HOLD")
        price = data.get("price", 0)
        reason = data.get("reason", "")

        # Əvvəlki qiymət bazadan götürülür (dummy previous_price=price qadağandır)
        from data.real_market_data import get_latest_price
        prev_price = get_latest_price(symbol)
        if prev_price is None or prev_price == price:
            prev_price = price  # İlk dəfə olduğunda eyni olabilir

        # Net R:R (Mərhələ 10): SL/TP-dən gross + round-trip komissiyalı net dəyər.
        try:
            from risk.stop_loss import calculate_stop_loss
            from risk.take_profit import calculate_take_profit
            from trading.order_manager import (
                calculate_net_rr,
                calculate_round_trip_commission,
                calculate_risk_reward,
            )

            _sl = calculate_stop_loss(price)
            _tp = calculate_take_profit(price)
            _gross_rr = calculate_risk_reward(price, _sl, _tp)
            _rt = calculate_round_trip_commission(price, _tp)
            _net_rr = calculate_net_rr(price, _sl, _tp, round_trip_commission=_rt)
            rr_text = (
                f"GrossR/R=1:{_gross_rr:.2f} | NetRR={_net_rr:.2f} | "
                f"RTKom={_rt:.4f}"
            )
        except Exception:
            rr_text = f"R/R=1:{data.get('risk_reward_ratio', 0)}"

        log_line = (
            f"{symbol} | Qiymət={price} AZN | Ssenari={data.get('best_scenario', 'N/A')} | "
            f"{rr_text} | Risk={'KİLİDLİ' if is_locked else 'AKTİV'} | "
            f"Qərar={decision}"
        )
        print(log_line)
        write_log(log_line)

        try:
            trade_result = execute_trade(
                decision=decision,
                symbol=symbol,
                current_price=price,
                previous_price=prev_price,
                reason=reason
            )
        except Exception as e:
            trade_result = f"Ticarət Xətası: {e}"

        print(f"Nəticə: {trade_result}")
        write_log(f"{symbol} | {trade_result}")
        trade_summaries.append({"symbol": symbol, "decision": decision, "result": trade_result})

    return {
        "capital": current_capital,
        "risk_locked": is_locked,
        "trades": trade_summaries
    }


def run_demo_loop(interval_seconds=60, max_cycles=None):
    """
    24/7 Fasiləsiz Avtonom Demo Ticarət Döngüsü.
    Başlanğıcda bazanı hazırlayır və Crash Recovery mexanizmini işə salır.
    """
    init_database()
    recovery = run_crash_recovery()
    print(f"[SİSTEM BƏRPASI] {recovery['message']}")
    write_log(f"Avtonom Demo Loop başladıldı. {recovery['message']}")
    log_system_event("INFO", "DEMO_LOOP", "24/7 Avtonom döngü başladıldı.")

    state = get_full_account_state()
    initial_capital = state["balance"]
    loop_counter = 0

    while True:
        print(f"\n=== Yeni Avtonom Analiz Dövrü (#{loop_counter + 1}) ===\n")
        cycle_result = run_demo_cycle()
        loop_counter += 1

        # Hər 10 dövrdən bir hesabat və ehtiyat nüsxə (backup) çıxar
        if loop_counter % 10 == 0:
            current_capital = cycle_result["capital"]
            total_trades = get_trade_count()
            buy_count = get_buy_count()
            sell_count = get_sell_count()

            report = generate_daily_report(
                initial_capital,
                current_capital,
                total_trades,
                sell_count,
                buy_count
            )
            print(report)
            write_log(report)
            backup_database()

        if max_cycles is not None and loop_counter >= max_cycles:
            print(f"\nDemo döngüsü {max_cycles} iterasiyadan sonra dayandırıldı.")
            break

        print(f"\n{interval_seconds} saniyə gözlənilir...\n")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    run_demo_loop()
