import time

from market.scanner import (
    scan_market
)

from trading.auto_trade import (
    execute_trade
)

from trading.trade_history import (
    get_trade_count,
    get_buy_count,
    get_sell_count
)

from database.account import (
    get_account_info
)

from reports.daily_report import (
    generate_daily_report
)

from logs.logger import (
    write_log
)


def run_demo_loop():

    write_log(
        "Demo Loop V5 başladıldı."
    )

    initial_capital, trading_mode = (
        get_account_info()
    )

    loop_counter = 0

    while True:

        print("\n=== Yeni Analiz Dövrü ===\n")

        market_results = scan_market()

        for symbol, data in market_results.items():

            decision = data.get(
                "decision",
                "HOLD"
            )

            price = data.get(
                "price",
                0
            )

            risk_status = data.get(
                "risk_status",
                "ACTIVE"
            )

            result = (
                f"{symbol} | "
                f"Price={price} | "
                f"Risk={risk_status} | "
                f"Decision={decision}"
            )

            if "rsi" in data:
                result += f" | RSI={data['rsi']}"

            if "macd" in data:
                result += f" | MACD={data['macd']}"

            print(result)

            write_log(result)

            try:

                trade_result = execute_trade(
                    decision,
                    symbol,
                    price,
                    price
                )

            except Exception as e:

                trade_result = (
                    f"Trade Error: {e}"
                )

            print(
                f"Trade Result: {trade_result}"
            )

            write_log(
                f"{symbol} | {trade_result}"
            )

        loop_counter += 1

        if loop_counter % 10 == 0:

            current_capital, trading_mode = (
                get_account_info()
            )

            total_trades = (
                get_trade_count()
            )

            buy_count = (
                get_buy_count()
            )

            sell_count = (
                get_sell_count()
            )

            report = generate_daily_report(
                initial_capital,
                current_capital,
                total_trades,
                sell_count,
                buy_count
            )

            print(report)

            write_log(report)

        print(
            "\n60 saniyə gözlənilir...\n"
        )

        time.sleep(60)


if __name__ == "__main__":
    run_demo_loop()