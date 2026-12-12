from database.db import get_connection


def get_settings():
    """İstifadəçi tənzimlənə bilən ayarları qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT risk_percent, max_drawdown, max_position_size, telegram_notifications
        FROM settings WHERE id = 1
    """)
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return {
            "risk_percent": 5.0,
            "max_drawdown": 0.05,
            "max_position_size": 100.0,
            "telegram_notifications": True
        }

    return {
        "risk_percent": row[0],
        "max_drawdown": row[1],
        "max_position_size": row[2],
        "telegram_notifications": bool(row[3])
    }


def update_settings(
    risk_percent=None,
    max_drawdown=None,
    max_position_size=None,
    telegram_notifications=None
):
    """Ayarları yeniləyir (yalnız göndərilənlər)."""
    conn = get_connection()
    cursor = conn.cursor()

    # Mövcud dəyərləri al
    current = get_settings()
    new_risk = risk_percent if risk_percent is not None else current["risk_percent"]
    new_dd = max_drawdown if max_drawdown is not None else current["max_drawdown"]
    new_mps = max_position_size if max_position_size is not None else current["max_position_size"]
    new_tg = telegram_notifications if telegram_notifications is not None else current["telegram_notifications"]

    cursor.execute("""
        UPDATE settings
        SET risk_percent = ?, max_drawdown = ?, max_position_size = ?,
            telegram_notifications = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = 1
    """, (new_risk, new_dd, new_mps, 1 if new_tg else 0))

    conn.commit()
    conn.close()
    return get_settings()