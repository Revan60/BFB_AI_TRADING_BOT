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
def update_balance(new_balance):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE account_state
    SET balance = ?
    WHERE id = 1
    """, (new_balance,))

    conn.commit()
    conn.close()