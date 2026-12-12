from database.db import get_connection


def log_decision(
    symbol,
    decision,
    confidence,
    reason,
    rsi=None,
    macd=None,
    news_signal="NEUTRAL",
    risk_status="ACTIVE"
):
    """
    AI qərarını və Azərbaycan dilində izahatını 'decisions' cədvəlinə yazır.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO decisions
        (symbol, decision, confidence, reason, rsi, macd, news_signal, risk_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        symbol,
        decision,
        round(float(confidence), 2),
        reason,
        rsi,
        macd,
        news_signal,
        risk_status
    ))

    conn.commit()
    conn.close()


def get_recent_decisions(limit=20):
    """Ən son AI qərarlarını qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT symbol, decision, confidence, reason, rsi, macd, news_signal, risk_status, created_at
        FROM decisions
        ORDER BY created_at DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows
