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

def show_portfolio():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT symbol, quantity, average_price
    FROM portfolio
    """)

    positions = cursor.fetchall()

    conn.close()

    return positions
