from database.db import get_connection


def create_position(symbol, quantity, price):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, quantity, average_price
    FROM portfolio
    WHERE symbol = ?
    """, (symbol,))

    existing_position = cursor.fetchone()

    if existing_position:

        position_id = existing_position[0]
        current_quantity = existing_position[1]
        current_average = existing_position[2]

        new_quantity = current_quantity + quantity

        new_average = (
            (current_quantity * current_average)
            + (quantity * price)
        ) / new_quantity

        cursor.execute("""
        UPDATE portfolio
        SET quantity = ?, average_price = ?
        WHERE id = ?
        """, (
            new_quantity,
            new_average,
            position_id
        ))

    else:

        cursor.execute("""
        INSERT INTO portfolio
        (symbol, quantity, average_price)
        VALUES
        (?, ?, ?)
        """, (
            symbol,
            quantity,
            price
        ))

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
def calculate_position_value():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT symbol, quantity, average_price
    FROM portfolio
    """)

    positions = cursor.fetchall()

    conn.close()

    total_value = 0

    for position in positions:

        quantity = position[1]
        average_price = position[2]

        total_value += (
            quantity *
            average_price
        )

    return total_value
def get_portfolio_summary():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT symbol, quantity, average_price
    FROM portfolio
    ORDER BY symbol
    """)

    positions = cursor.fetchall()

    conn.close()

    return positions

def get_detailed_portfolio():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT symbol, quantity, average_price
    FROM portfolio
    """)

    positions = cursor.fetchall()

    conn.close()

    portfolio = []

    for position in positions:

        symbol = position[0]
        quantity = position[1]
        average_price = position[2]

        value = quantity * average_price

        portfolio.append(
            (
                symbol,
                quantity,
                average_price,
                value
            )
        )

    return portfolio