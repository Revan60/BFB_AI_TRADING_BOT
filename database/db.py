import glob
import os
import sqlite3
from datetime import datetime

from config import (
    DATABASE_NAME,
    INITIAL_CAPITAL,
    MAX_DRAWDOWN
)


def get_connection():
    """SQLite əlaqəsi yaradır (WAL rejimi və foreign key dəstəyi ilə)."""
    db_dir = os.path.dirname(DATABASE_NAME)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DATABASE_NAME, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_database():
    """Cədvəlləri yaradır və mövcud məlumatları qoruyaraq miqrasiya edir."""
    conn = get_connection()
    cursor = conn.cursor()

    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    if os.path.exists(schema_path):
        with open(schema_path, "r", encoding="utf-8") as f:
            cursor.executescript(f.read())

    # account_state miqrasiyası (high_water_mark, free_cash, risk_locked)
    cursor.execute("PRAGMA table_info(account_state)")
    acc_cols = [c[1] for c in cursor.fetchall()]
    if "high_water_mark" not in acc_cols:
        cursor.execute("ALTER TABLE account_state ADD COLUMN high_water_mark REAL DEFAULT 1000.0")
    if "free_cash" not in acc_cols:
        cursor.execute("ALTER TABLE account_state ADD COLUMN free_cash REAL DEFAULT 1000.0")
    if "risk_locked" not in acc_cols:
        cursor.execute("ALTER TABLE account_state ADD COLUMN risk_locked INTEGER DEFAULT 0")
    if "updated_at" not in acc_cols:
        cursor.execute("ALTER TABLE account_state ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    # settings miqrasiyası
    cursor.execute("PRAGMA table_info(settings)")
    set_cols = [c[1] for c in cursor.fetchall()]
    if "max_drawdown" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN max_drawdown REAL DEFAULT 0.05")
    if "max_position_size" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN max_position_size REAL DEFAULT 100.0")
    if "telegram_notifications" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN telegram_notifications INTEGER DEFAULT 1")
    if "updated_at" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    if "commission_rate" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN commission_rate REAL DEFAULT 0.003")
    if "min_commission_fee" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN min_commission_fee REAL DEFAULT 1.0")
    if "min_net_rr" not in set_cols:
        cursor.execute("ALTER TABLE settings ADD COLUMN min_net_rr REAL DEFAULT 2.0")

    # orders miqrasiyası (komissiya + Net R:R)
    cursor.execute("PRAGMA table_info(orders)")
    ord_cols = [c[1] for c in cursor.fetchall()]
    if "commission" not in ord_cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN commission REAL DEFAULT 0")
    if "gross_rr" not in ord_cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN gross_rr REAL DEFAULT 0")
    if "net_rr" not in ord_cols:
        cursor.execute("ALTER TABLE orders ADD COLUMN net_rr REAL DEFAULT 0")

    # trades miqrasiyası
    cursor.execute("PRAGMA table_info(trades)")
    tr_cols = [c[1] for c in cursor.fetchall()]
    if "commission" not in tr_cols:
        cursor.execute("ALTER TABLE trades ADD COLUMN commission REAL DEFAULT 0")
    if "gross_rr" not in tr_cols:
        cursor.execute("ALTER TABLE trades ADD COLUMN gross_rr REAL DEFAULT 0")
    if "net_rr" not in tr_cols:
        cursor.execute("ALTER TABLE trades ADD COLUMN net_rr REAL DEFAULT 0")

    # market_data miqrasiyası (source sütunu)
    cursor.execute("PRAGMA table_info(market_data)")
    md_cols = [c[1] for c in cursor.fetchall()]
    if "source" not in md_cols:
        cursor.execute("ALTER TABLE market_data ADD COLUMN source TEXT DEFAULT 'UNKNOWN'")

    # risk_percent_audit cədvəli
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS risk_percent_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        old_percent REAL NOT NULL,
        new_percent REAL NOT NULL,
        changed_by TEXT NOT NULL,
        changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        reason TEXT
    )
    """)

    # İlkin sətirlər
    cursor.execute("""
    INSERT OR IGNORE INTO account_state (id, balance, free_cash, high_water_mark, trading_mode, risk_locked)
    VALUES (1, ?, ?, ?, 'DEMO', 0)
    """, (INITIAL_CAPITAL, INITIAL_CAPITAL, INITIAL_CAPITAL))

    cursor.execute("""
    INSERT OR IGNORE INTO settings (id, risk_percent, max_drawdown, max_position_size, telegram_notifications)
    VALUES (1, 5.0, ?, 100.0, 1)
    """, (MAX_DRAWDOWN,))

    cursor.execute("""
    UPDATE account_state
    SET high_water_mark = CASE WHEN high_water_mark IS NULL OR high_water_mark = 0 THEN balance ELSE high_water_mark END,
        free_cash = CASE WHEN free_cash IS NULL THEN balance ELSE free_cash END
    WHERE id = 1
    """)

    conn.commit()
    conn.close()



def run_crash_recovery():
    """
    Qəza və ya qəfil restart sonrası bərpa mexanizmi:
    1. 'PENDING' statuslu yarımçıq sifarişləri ləğv edir (təhlükəsizlik üçün).
    2. Pik kapitalı və dinamik 5% drawdown kilidini yoxlayır.
    3. Portfel və mövqeləri sinxronlaşdırır.
    4. Hadisəni system_logs-a qeyd edir və Azərbaycan dilində hesabat qaytarır.
    """
    init_database()
    conn = get_connection()
    cursor = conn.cursor()

    info = {
        "cancelled_orders": 0,
        "recovered_positions": 0,
        "balance": 0.0,
        "high_water_mark": 0.0,
        "risk_locked": False,
        "message": ""
    }

    try:
        cursor.execute("SELECT id FROM orders WHERE status = 'PENDING'")
        pending = cursor.fetchall()
        for p in pending:
            cursor.execute("""
            UPDATE orders
            SET status = 'RECOVERED_CANCELLED',
                reason = 'Sistem restart: təsdiqlənməmiş sifariş ləğv edildi.',
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """, (p[0],))
        info["cancelled_orders"] = len(pending)

        cursor.execute("SELECT balance, free_cash, high_water_mark, risk_locked FROM account_state WHERE id = 1")
        acc = cursor.fetchone()
        balance = acc[0] if acc and acc[0] is not None else INITIAL_CAPITAL
        hwm = acc[2] if acc and acc[2] is not None else balance
        risk_locked = bool(acc[3]) if acc else False

        if balance > hwm:
            hwm = balance
            cursor.execute("UPDATE account_state SET high_water_mark = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1", (hwm,))

        drawdown_limit = hwm * (1.0 - MAX_DRAWDOWN)
        if balance <= drawdown_limit or risk_locked:
            if not risk_locked:
                risk_locked = True
                cursor.execute("UPDATE account_state SET risk_locked = 1, updated_at = CURRENT_TIMESTAMP WHERE id = 1")
                dd_pct = ((hwm - balance) / hwm) * 100.0 if hwm > 0 else 0.0
                cursor.execute("""
                INSERT INTO risk_events (event_type, details, capital_at_event, high_water_mark, drawdown_percent)
                VALUES ('CRASH_RECOVERY_LOCK', 'Restart zamanı 5% dinamik drawdown aşıldığı üçün kilid aktivləşdirildi.', ?, ?, ?)
                """, (balance, hwm, dd_pct))
            else:
                cursor.execute("UPDATE account_state SET risk_locked = 1, updated_at = CURRENT_TIMESTAMP WHERE id = 1")

        cursor.execute("SELECT symbol, quantity, average_price FROM portfolio")
        ports = cursor.fetchall()
        for s, q, ap in ports:
            cursor.execute("""
            INSERT INTO positions (symbol, quantity, average_price, current_price, market_value, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(symbol) DO UPDATE SET quantity=excluded.quantity, average_price=excluded.average_price, updated_at=CURRENT_TIMESTAMP
            """, (s, q, ap, ap, q * ap))
        info["recovered_positions"] = len(ports)
        info["balance"] = balance
        info["high_water_mark"] = hwm
        info["risk_locked"] = risk_locked

        summary = (
            f"Bərpa tamamlandı: {info['cancelled_orders']} yarımçıq sifariş ləğv edildi, "
            f"{info['recovered_positions']} mövqe yoxlanıldı. "
            f"Balans={balance:.2f} AZN, Pik Kapital={hwm:.2f} AZN, "
            f"Risk Kilidi={'AKTİV' if risk_locked else 'DEAKTİV'}."
        )
        info["message"] = summary
        cursor.execute("INSERT INTO system_logs (level, source, message) VALUES ('INFO', 'CRASH_RECOVERY', ?)", (summary,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        err = f"Crash Recovery xətası: {str(e)}"
        info["message"] = err
        cursor.execute("INSERT INTO system_logs (level, source, message) VALUES ('ERROR', 'CRASH_RECOVERY', ?)", (err,))
        conn.commit()
    finally:
        conn.close()

    return info


def backup_database(backup_dir="database/backups", max_backups=10):
    """
    SQLite verilənlər bazasının atomik ehtiyat nüsxəsini (backup) çıxarır.
    Köhnə nüsxələri avtomatik silərək maksimum max_backups sayda saxlayır.
    """
    if not os.path.exists(DATABASE_NAME):
        return {"success": False, "error": "Verilənlər bazası tapılmadı.", "path": None}

    os.makedirs(backup_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(backup_dir, f"bot_data_backup_{ts}.db")

    try:
        src = get_connection()
        dst = sqlite3.connect(backup_file)
        src.backup(dst)
        dst.close()
        src.close()

        existing = sorted(glob.glob(os.path.join(backup_dir, "bot_data_backup_*.db")), key=os.path.getmtime)
        if len(existing) > max_backups:
            for old in existing[:-max_backups]:
                try:
                    os.remove(old)
                except Exception:
                    pass

        log_system_event("INFO", "DATABASE_BACKUP", f"Uğurlu ehtiyat nüsxəsi: {os.path.basename(backup_file)}")
        return {
            "success": True,
            "path": backup_file,
            "filename": os.path.basename(backup_file),
            "size_bytes": os.path.getsize(backup_file)
        }
    except Exception as e:
        log_system_event("ERROR", "DATABASE_BACKUP", f"Backup xətası: {str(e)}")
        return {"success": False, "error": str(e), "path": None}


def log_system_event(level, source, message):
    """Sistem jurnalına qeyd əlavə edir."""
    try:
        conn = get_connection()
        conn.execute("INSERT INTO system_logs (level, source, message) VALUES (?, ?, ?)", (level, source, message))
        conn.commit()
        conn.close()
    except Exception:
        pass


def log_risk_event(event_type, details, capital_at_event, high_water_mark, drawdown_percent):
    """Risk hadisəsini qeyd edir."""
    try:
        conn = get_connection()
        conn.execute("""
        INSERT INTO risk_events (event_type, details, capital_at_event, high_water_mark, drawdown_percent)
        VALUES (?, ?, ?, ?, ?)
        """, (event_type, details, capital_at_event, high_water_mark, drawdown_percent))
        conn.commit()
        conn.close()
    except Exception:
        pass


def update_high_water_mark(current_capital):
    """Pik kapitalı yeniləyir və lazım gələrsə qeydiyyat aparır."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT high_water_mark FROM account_state WHERE id = 1")
        row = cursor.fetchone()
        hwm = row[0] if row and row[0] is not None else INITIAL_CAPITAL
        if current_capital > hwm:
            cursor.execute("UPDATE account_state SET high_water_mark = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1", (current_capital,))
            conn.commit()
            log_system_event("INFO", "RISK_MANAGER", f"Yeni Pik Kapital: {current_capital:.2f} AZN (Əvvəlki: {hwm:.2f} AZN)")
            conn.close()
            return current_capital
        conn.close()
        return hwm
    except Exception:
        return current_capital


if __name__ == "__main__":
    init_database()
    print("Məlumat bazası və cədvəllər uğurla inisializasiya edildi.")

