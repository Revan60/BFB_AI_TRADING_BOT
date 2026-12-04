from database.db import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
SELECT *
FROM trades
""")

trades = cursor.fetchall()

for trade in trades:
    print(trade)

conn.close()