from database.db import get_connection


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Hesab məlumatları
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS account_state (
        id INTEGER PRIMARY KEY,
        balance REAL,
        trading_mode TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Ayarlar
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY,
        risk_percent REAL
    )
    """)

    # Portfel
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS portfolio (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT,
        quantity REAL,
        average_price REAL
    )
    """)

    # Əməliyyat tarixçəsi
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT,
        trade_type TEXT,
        quantity REAL,
        price REAL,
        pnl REAL DEFAULT 0,
        trade_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # İlkin hesab məlumatları
    cursor.execute("""
    INSERT OR IGNORE INTO account_state
    (id, balance, trading_mode)
    VALUES
    (1, 1000.0, 'DEMO')
    """)

    # İlkin risk parametri
    cursor.execute("""
    INSERT OR IGNORE INTO settings
    (id, risk_percent)
    VALUES
    (1, 5.0)
    """)

    conn.commit()
    conn.close()

    print("Verilənlər bazası hazırdır.")


if __name__ == "__main__":
    create_tables()