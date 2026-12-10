from database.db import get_connection


def calculate_profit(
    current_capital,
    initial_capital
):

    return current_capital - initial_capital


def calculate_profit_percent(
    current_capital,
    initial_capital
):

    profit = current_capital - initial_capital

    return (
        profit /
        initial_capital
    ) * 100


def get_total_pnl():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT SUM(pnl)
    FROM trades
    """)

    result = cursor.fetchone()

    conn.close()

    if result[0] is None:
        return 0

    return round(result[0], 2)


def get_winning_trades():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM trades
    WHERE pnl > 0
    """)

    result = cursor.fetchone()[0]

    conn.close()

    return result


def get_losing_trades():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM trades
    WHERE pnl < 0
    """)

    result = cursor.fetchone()[0]

    conn.close()

    return result


def get_total_trades():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM trades
    WHERE trade_type = 'SELL'
    """)

    result = cursor.fetchone()[0]

    conn.close()

    return result


def get_win_rate():

    total = get_total_trades()

    if total == 0:
        return 0

    wins = get_winning_trades()

    return round(
        (wins / total) * 100,
        2
    )