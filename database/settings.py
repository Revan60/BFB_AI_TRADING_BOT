from config import COMMISSION_RATE, MIN_COMMISSION_FEE, MIN_NET_RR
from database.db import get_connection


def _ensure_settings_columns(cursor):
    """Köhnə (miqrasiya olunmamış) bazada komissiya sütunlarını əlavə edir."""
    cursor.execute("PRAGMA table_info(settings)")
    cols = [c[1] for c in cursor.fetchall()]
    if cols and "commission_rate" not in cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN commission_rate REAL DEFAULT 0.003")
    if cols and "min_commission_fee" not in cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN min_commission_fee REAL DEFAULT 1.0")
    if cols and "min_net_rr" not in cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN min_net_rr REAL DEFAULT 2.0")


def get_settings():
    """İstifadəçi tənzimlənə bilən ayarları qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    _ensure_settings_columns(cursor)
    conn.commit()
    cursor.execute("""
        SELECT risk_percent, max_drawdown, max_position_size, telegram_notifications,
               commission_rate, min_commission_fee, min_net_rr
        FROM settings WHERE id = 1
    """)
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return {
            "risk_percent": 5.0,
            "max_drawdown": 0.05,
            "max_position_size": 100.0,
            "telegram_notifications": True,
            "commission_rate": COMMISSION_RATE,
            "min_commission_fee": MIN_COMMISSION_FEE,
            "min_net_rr": MIN_NET_RR,
        }

    return {
        "risk_percent": row[0],
        "max_drawdown": row[1],
        "max_position_size": row[2],
        "telegram_notifications": bool(row[3]),
        "commission_rate": row[4] if row[4] is not None else COMMISSION_RATE,
        "min_commission_fee": row[5] if row[5] is not None else MIN_COMMISSION_FEE,
        "min_net_rr": row[6] if row[6] is not None else MIN_NET_RR,
    }


def update_settings(
    risk_percent=None,
    max_drawdown=None,
    max_position_size=None,
    commission_rate=None,
    min_commission_fee=None,
    min_net_rr=None,
    telegram_notifications=None
):
    """Ayarları yeniləyir (yalnız göndərilənlər)."""
    conn = get_connection()
    cursor = conn.cursor()
    _ensure_settings_columns(cursor)

    # Mövcud dəyərləri al
    current = get_settings()
    new_risk = risk_percent if risk_percent is not None else current["risk_percent"]
    new_dd = max_drawdown if max_drawdown is not None else current["max_drawdown"]
    new_mps = max_position_size if max_position_size is not None else current["max_position_size"]
    new_tg = telegram_notifications if telegram_notifications is not None else current["telegram_notifications"]
    new_rate = commission_rate if commission_rate is not None else current["commission_rate"]
    new_fee = min_commission_fee if min_commission_fee is not None else current["min_commission_fee"]
    new_rr = min_net_rr if min_net_rr is not None else current["min_net_rr"]

    cursor.execute("""
        UPDATE settings
        SET risk_percent = ?, max_drawdown = ?, max_position_size = ?,
            commission_rate = ?, min_commission_fee = ?, min_net_rr = ?,
            telegram_notifications = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = 1
    """, (new_risk, new_dd, new_mps, new_rate, new_fee, new_rr, 1 if new_tg else 0))

    conn.commit()
    conn.close()
    return get_settings()