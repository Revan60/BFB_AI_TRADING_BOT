from reports.daily_report import (
    generate_daily_report
)


report = generate_daily_report(
    initial_capital=1000,
    current_capital=1075,
    total_trades=12,
    winning_trades=8,
    losing_trades=4
)

print(report)