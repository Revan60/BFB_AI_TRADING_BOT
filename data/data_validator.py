from datetime import datetime, timedelta
from database.db import get_connection

def validate_market_data(symbol):
    """
    Məlumatların tamlığını və aktuallığını yoxlayır.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Ən son qeydi al
    cursor.execute("""
        SELECT recorded_at, price FROM market_data 
        WHERE symbol = ? 
        ORDER BY recorded_at DESC LIMIT 1
    """, (symbol,))
    
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        return False, "Məlumat tapılmadı."

    recorded_at_str = result[0]
    try:
        # SQLite-dan gələn vaxtı parse et (Default: YYYY-MM-DD HH:MM:SS)
        recorded_at = datetime.strptime(recorded_at_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        # Bəzən format fərqli ola bilər
        return True, "Məlumat var, lakin vaxt formatı fərqlidir."

    # Əgər məlumat 24 saatdan köhnədirsə (BFB həftəsonu istisna olmaqla)
    if datetime.now() - recorded_at > timedelta(hours=24):
        # Həftəsonu yoxlanışı gələcəkdə əlavə edilə bilər
        return False, "Məlumat köhnədir (Stale data)."

    price = result[1]
    if price <= 0:
        return False, "Qiymət xətalıdır (<= 0)."

    return True, "Məlumat etibarlıdır."

def check_data_consistency(symbol, new_price):
    """
    Yeni gələn qiymətin əvvəlki qiymətlərlə məntiqli uyğunluğunu yoxlayır.
    Məsələn: Qiymət bir anda 50% dəyişibsə, xəta ola bilər.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT price FROM market_data 
        WHERE symbol = ? 
        ORDER BY recorded_at DESC LIMIT 1
    """, (symbol,))
    last_price_row = cursor.fetchone()
    conn.close()
    
    if not last_price_row:
        return True # İlk qiymətdirsə keç
    
    last_price = last_price_row[0]
    change_pct = abs((new_price - last_price) / last_price) * 100
    
    if change_pct > 30: # 30%-dən çox kəskin dəyişiklik şübhəlidir
        return False
        
    return True
