from database.db import get_connection


def get_account_info():
    """Köhnə koda tam uyğunluq üçün (balance, trading_mode) qaytarır."""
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


def get_full_account_state():
    """Genişləndirilmiş hesab vəziyyətini (balans, sərbəst nağd, pik kapital, rejim, risk kilidi) qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT balance, free_cash, high_water_mark, trading_mode, risk_locked
    FROM account_state
    WHERE id = 1
    """)

    result = cursor.fetchone()
    conn.close()

    if result is None:
        return {
            "balance": 1000.0,
            "free_cash": 1000.0,
            "high_water_mark": 1000.0,
            "trading_mode": "DEMO",
            "risk_locked": False
        }

    return {
        "balance": result[0],
        "free_cash": result[1],
        "high_water_mark": result[2],
        "trading_mode": result[3],
        "risk_locked": bool(result[4])
    }


def update_balance(new_balance):
    """Balansı yeniləyir və sərbəst nağd pulu sinxronlaşdırır."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE account_state
    SET balance = ?, free_cash = ?, updated_at = CURRENT_TIMESTAMP
    WHERE id = 1
    """, (new_balance, new_balance))

    conn.commit()
    conn.close()


def set_risk_lock(locked: bool):
    """Risk kilidi statusunu dəyişir."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE account_state
    SET risk_locked = ?, updated_at = CURRENT_TIMESTAMP
    WHERE id = 1
    """, (1 if locked else 0,))

    conn.commit()
    conn.close()
