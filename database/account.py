from database.db import get_connection


def get_account_info():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT balance, trading_mode
    FROM account_state
    WHERE id = 1
    """)

    result = cursor.fetchone()

    conn.close()

    if result is None:
        return (1000.0, "DEMO")

    return result