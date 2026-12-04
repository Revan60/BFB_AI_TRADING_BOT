from database.db import get_connection


def create_position(symbol, quantity, price):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO portfolio
    (symbol, quantity, average_price)
    VALUES
    (?, ?, ?)
    """, (symbol, quantity, price))

    conn.commit()
    conn.close()

    print(f"{symbol} portfelə əlavə edildi.")
