import sys
from config import PROJECT_NAME, VERSION, INITIAL_CAPITAL
from database.db import init_database, run_crash_recovery, backup_database
from database.account import get_full_account_state
from trading.portfolio import calculate_position_value, get_portfolio_summary
from trading.demo_loop import run_demo_loop, run_demo_cycle
from risk.risk_manager import calculate_drawdown_limit, get_risk_status
from reports.performance import calculate_profit, calculate_profit_percent


def print_dashboard():
    """Mövcud portfel, dinamik pik kapital və risk vəziyyətini ekrana çıxarır."""
    state = get_full_account_state()
    balance = state["balance"]
    hwm = state["high_water_mark"]
    trading_mode = state["trading_mode"]

    portfolio_value = calculate_position_value()
    positions = get_portfolio_summary()
    total_capital = balance + portfolio_value

    risk_limit = calculate_drawdown_limit(hwm)
    risk_status = get_risk_status(total_capital)

    profit = calculate_profit(total_capital, INITIAL_CAPITAL)
    profit_percent = calculate_profit_percent(total_capital, INITIAL_CAPITAL)

    print("=" * 55)
    print(f"{PROJECT_NAME} (v{VERSION})")
    print("=" * 55)
    print(f"Rejim:             {trading_mode}")
    print(f"Nağd Balans:       {balance:.2f} AZN")
    print(f"Portfel Dəyəri:    {portfolio_value:.2f} AZN")
    print(f"Ümumi Kapital:     {total_capital:.2f} AZN")
    print(f"Pik Kapital (HWM): {hwm:.2f} AZN")
    print(f"5% Risk Limiti:    {risk_limit:.2f} AZN")
    print(f"Risk Statusu:      {risk_status}")
    print(f"Mənfəət:           {profit:.2f} AZN ({profit_percent:.2f}%)")

    print("\nAÇIQ MÖVQELƏR:")
    if not positions:
        print("  Portfel hazırda boşdur.")
    else:
        for symbol, quantity, avg_price in positions:
            print(f"  - {symbol} | {quantity} lot | Orta alış: {avg_price:.2f} AZN")
    print("=" * 55)


def main():
    init_database()
    recovery = run_crash_recovery()
    print(f"[SİSTEM BƏRPASI] {recovery['message']}")

    print_dashboard()

    if "--loop" in sys.argv:
        run_demo_loop()
    else:
        print("\nTək analiz dövrü işə salınır (24/7 rejim üçün '--loop' əlavə edin)...")
        run_demo_cycle()
        backup_database()
        print("\nBFB AI Trading Bot dövrü tamamladı.")


if __name__ == "__main__":
    main()
