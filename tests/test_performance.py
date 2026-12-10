from reports.performance import (
    get_total_pnl,
    get_winning_trades,
    get_losing_trades,
    get_total_trades,
    get_win_rate
)

print("PnL:", get_total_pnl())
print("Wins:", get_winning_trades())
print("Losses:", get_losing_trades())
print("Trades:", get_total_trades())
print("Win Rate:", get_win_rate())