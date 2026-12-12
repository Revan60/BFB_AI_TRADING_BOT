from database.db import get_connection
from database.account import get_account_info
from market.market_data import get_live_price


def create_position(symbol, quantity, price):
    """
    Portfelə yeni səhm əlavə edir və ya mövcud mövqeni yeniləyir.
    Həm legacy 'portfolio', həm də yeni 'positions' cədvəlini sinxron saxlayır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Mövcud mövqeni yoxla
        cursor.execute("""
        SELECT quantity, average_price
        FROM portfolio
        WHERE symbol = ?
        """, (symbol,))
        
        existing = cursor.fetchone()

        if existing:
            curr_qty, curr_avg = existing
            new_qty = curr_qty + quantity
            new_avg = ((curr_qty * curr_avg) + (quantity * price)) / new_qty

            cursor.execute("""
            UPDATE portfolio
            SET quantity = ?, average_price = ?, updated_at = CURRENT_TIMESTAMP
            WHERE symbol = ?
            """, (new_qty, new_avg, symbol))
        else:
            new_qty = quantity
            new_avg = price
            cursor.execute("""
            INSERT INTO portfolio (symbol, quantity, average_price)
            VALUES (?, ?, ?)
            """, (symbol, quantity, price))

        # 2. 'positions' cədvəlini sinxronlaşdır
        cursor.execute("""
        INSERT INTO positions (symbol, quantity, average_price, current_price, market_value, updated_at)
        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(symbol) DO UPDATE SET
            quantity = excluded.quantity,
            average_price = excluded.average_price,
            market_value = excluded.quantity * excluded.current_price,
            updated_at = CURRENT_TIMESTAMP
        """, (symbol, new_qty, new_avg, price, new_qty * price))

        conn.commit()
        print(f"✅ {symbol} portfelə əlavə edildi/yeniləndi.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Portfel yenilənmə xətası: {e}")
    finally:
        conn.close()


def calculate_position_value():
    """
    Bütün açıq mövqələrin cari bazar dəyərini hesablayır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT symbol, quantity FROM portfolio")
    positions = cursor.fetchall()
    conn.close()

    total_value = 0
    for symbol, quantity in positions:
        price = get_live_price(symbol)
        if price is None:
            # Qiymət tapılmadıqda orta alış qiymətini istifadə et (ehtiyat variant)
            continue
        total_value += (quantity * price)
    
    return total_value


def get_current_capital():
    """
    Ümumi kapitalı (balans + portfel dəyəri) qaytarır.
    """
    balance, _mode = get_account_info()
    portfolio_value = calculate_position_value()
    return balance + portfolio_value


def get_portfolio_summary():
    """Köhnə kodlarla uyğunluq üçün qısa xülasə."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT symbol, quantity, average_price FROM portfolio ORDER BY symbol")
    rows = cursor.fetchall()
    conn.close()
    return rows


def sync_positions_table():
    """
    Bütün mövqələrin cari qiymətlərini yeniləyir və 'positions' cədvəlini tam sinxronlaşdırır.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT symbol, quantity, average_price FROM portfolio")
    rows = cursor.fetchall()
    
    for symbol, quantity, avg_price in rows:
        curr_price = get_live_price(symbol) or avg_price
        market_value = quantity * curr_price
        unrealized_pnl = (curr_price - avg_price) * quantity
        
        cursor.execute("""
        INSERT INTO positions (symbol, quantity, average_price, current_price, market_value, unrealized_pnl, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(symbol) DO UPDATE SET
            quantity = excluded.quantity,
            average_price = excluded.average_price,
            current_price = excluded.current_price,
            market_value = excluded.market_value,
            unrealized_pnl = excluded.unrealized_pnl,
            updated_at = CURRENT_TIMESTAMP
        """, (symbol, quantity, avg_price, curr_price, market_value, unrealized_pnl))

    conn.commit()
    conn.close()


def get_detailed_portfolio():
    """
    Genişləndirilmiş portfel hesabatı.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT symbol, quantity, average_price, current_price, market_value, unrealized_pnl 
    FROM positions
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows
