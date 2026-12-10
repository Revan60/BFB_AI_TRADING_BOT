from reports.performance import (
    get_total_pnl,
    get_winning_trades,
    get_losing_trades,
    get_total_trades,
    get_win_rate
)


def generate_daily_report(
    initial_capital,
    current_capital,
    total_trades=None,
    winning_trades=None,
    losing_trades=None
):

    total_pnl = get_total_pnl()

    win_count = get_winning_trades()

    loss_count = get_losing_trades()

    trade_count = get_total_trades()

    win_rate = get_win_rate()

    report = f"""
========== DAILY REPORT ==========

Initial Capital: {initial_capital:.2f} AZN

Current Capital: {current_capital:.2f} AZN

Total PnL: {total_pnl:.2f} AZN

Total Trades: {trade_count}

Winning Trades: {win_count}

Losing Trades: {loss_count}

Win Rate: {win_rate:.2f}%

==================================
"""

    return report