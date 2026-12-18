import requests
from bs4 import BeautifulSoup
from database.db import get_connection, log_system_event
from datetime import datetime

BFB_URL = "https://www.bfb.az/en/market-watch"

def fetch_bfb_prices():
    """
    BFB rəsmi saytından canlı qiymətləri toplayır və bazaya qeyd edir.
    """
    try:
        response = requests.get(
            BFB_URL,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        rows = soup.find_all("div", class_="quotes_row")

        stocks = []
        conn = get_connection()
        cursor = conn.cursor()

        for row in rows:
            ticker_tag = row.find("span", class_="quotes_ticker")
            price_tag = row.find("span", class_="quotes_price")
            
            if not ticker_tag or not price_tag:
                continue

            ticker = ticker_tag.get_text(strip=True)
            raw_price = price_tag.get_text(" ", strip=True)
            
            # Qiymət təmizlənməsi (▲, ▼, –, və s. simvolların silinməsi)
            price_text = raw_price.replace("▲", "").replace("▼", "").replace("–", "").strip()
            
            try:
                # Məsələn: "1.25 AZN" -> 1.25
                price = float(price_text.split()[0])
            except (ValueError, IndexError):
                continue

            stocks.append({"ticker": ticker, "price": price})

            # Bazaya (market_data cədvəlinə) qeyd et — mənbə dəyişdirmək üçün 'source' qeydi
            cursor.execute("""
                INSERT INTO market_data (symbol, price, source)
                VALUES (?, ?, 'BFB')
            """, (ticker, price))

        conn.commit()
        conn.close()
        
        log_system_event("INFO", "DATA_COLLECTOR", f"MARKET_DATA_RECEIVED: BFB-dən {len(stocks)} səhm qiyməti yeniləndi.")
        return stocks

    except Exception as e:
        log_system_event("ERROR", "DATA_COLLECTOR", f"BFB qiymət toplama xətası: {str(e)}")
        print(f"BFB Fetch Error: {e}")
        return []

def get_latest_price(symbol):
    """
    Müəyyən bir simvol üçün bazadan ən son qiyməti gətirir.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT price FROM market_data 
        WHERE symbol = ? 
        ORDER BY recorded_at DESC LIMIT 1
    """, (symbol,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def get_price_history_from_db(symbol, limit=20):
    """
    Bazadan tarixi qiymət siyahısını gətirir.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT price FROM market_data 
        WHERE symbol = ? 
        ORDER BY recorded_at DESC LIMIT ?
    """, (symbol, limit))
    results = cursor.fetchall()
    conn.close()
    
    # Ən köhnədən təzəyə sırala
    return [r[0] for r in reversed(results)]
