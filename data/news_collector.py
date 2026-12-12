import requests
from bs4 import BeautifulSoup
from database.db import get_connection, log_system_event

BFB_NEWS_URL = "https://www.bfb.az/en/news"

def fetch_bfb_news():
    """
    BFB rəsmi xəbərlərini toplayır və bazaya qeyd edir.
    """
    try:
        response = requests.get(
            BFB_NEWS_URL,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        # BFB xəbər strukturu (ehtimal olunan div/class-lar)
        news_items = soup.find_all("div", class_="news_item") # Saytın strukturuna görə dəyişə bilər
        
        if not news_items:
            # Alternativ strukturu yoxla
            news_items = soup.find_all("a", class_="news_block")

        conn = get_connection()
        cursor = conn.cursor()
        count = 0

        for item in news_items:
            title_tag = item.find("div", class_="news_title") or item.find("h3")
            if not title_tag:
                continue
            
            title = title_tag.get_text(strip=True)
            # Təkrarlanan xəbərləri qeyd etməmək üçün yoxla
            cursor.execute("SELECT id FROM system_logs WHERE message LIKE ?", (f"NEWS: {title}%",))
            if cursor.fetchone():
                continue

            # Hələlik xəbərləri system_logs və ya gələcəkdə 'news' cədvəlinə yaza bilərik
            # Baza sxemində 'news' cədvəli PLAN.md-də var, amma schema.sql-də yoxdursa əlavə edək
            cursor.execute("""
                INSERT INTO system_logs (level, source, message)
                VALUES ('INFO', 'NEWS_COLLECTOR', ?)
            """, (f"NEWS: {title}",))
            count += 1

        conn.commit()
        conn.close()
        
        if count > 0:
            log_system_event("INFO", "NEWS_COLLECTOR", f"{count} yeni xəbər tapıldı.")
        
        return count

    except Exception as e:
        log_system_event("ERROR", "NEWS_COLLECTOR", f"BFB xəbər toplama xətası: {str(e)}")
        print(f"BFB News Error: {e}")
        return 0

def get_latest_news_signal():
    """
    Xəbərlərin ümumi tonunu (Bullish/Bearish/Neutral) müəyyən edir.
    Hələlik sadə məntiq: Açar sözlərə görə.
    """
    # Bu funksiya gələcəkdə NLP ilə təkmilləşdiriləcək.
    return "NEUTRAL"
