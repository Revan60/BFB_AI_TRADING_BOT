import time

from market.market_data import (
    get_price_history,
    get_live_price
)

from market.watchlist import (
    GLOBAL_WATCHLIST
)

from indicators.rsi import (
    calculate_rsi
)

from indicators.ema import (
    calculate_ema
)

from indicators.macd import (
    calculate_macd
)

from indicators.decision_engine import (
    make_decision
)

from trading.auto_trade import (
    execute_trade
)

from reports.daily_report import (
    generate_daily_report
)

from logs.logger import (
    write_log
)


def run_demo_loop():

    write_log(
        "Demo Loop V4 başladıldı."
    )

    initial_capital = 1000
    current_capital = 1000

    total_trades = 0
    winning_trades = 0
    losing_trades = 0

    loop_counter = 0

    while True:

        print("\n=== Yeni Analiz Dövrü ===\n")

        for symbol in GLOBAL_WATCHLIST:

            prices = get_price_history(
                symbol
            )

            if len(prices) < 10:

                write_log(
                    f"{symbol}: kifayət qədər məlumat yoxdur."
                )

                continue

            current_price = get_live_price(
                symbol
            )

            previous_price = prices[-2]

            rsi = calculate_rsi(
                prices
            )

            ema = calculate_ema(
                prices
            )

            macd = calculate_macd(
                prices
            )

            decision = make_decision(
                rsi,
                macd,
                "ACTIVE"
            )

            result = (
                f"{symbol} | "
                f"Price={current_price} | "
                f"RSI={rsi} | "
                f"EMA={ema} | "
                f"MACD={macd} | "
                f"Decision={decision}"
            )

            print(result)

            write_log(
                result
            )

            trade_result = execute_trade(
                decision,
                symbol,
                current_price,
                previous_price
            )

            print(
                f"Trade Result: {trade_result}"
            )

            write_log(
                f"{symbol} | {trade_result}"
            )

            if decision in ["BUY", "SELL"]:

                total_trades += 1

        loop_counter += 1

        # Hər 10 dövrdən bir hesabat çıxar
        if loop_counter % 10 == 0:

            report = generate_daily_report(
                initial_capital,
                current_capital,
                total_trades,
                winning_trades,
                losing_trades
            )

            print(report)

            write_log(report)

        print(
            "\n60 saniyə gözlənilir...\n"
        )

        time.sleep(60)


if __name__ == "__main__":
    run_demo_loop()