from database.account import set_risk_lock, get_full_account_state
from database.db import log_risk_event, log_system_event, get_connection
from notifications.telegram_bot import send_telegram_message


def execute_emergency_stop(reason="Təhlükəsizlik dayandırılması"):
    """
    Sistemi dərhal bloklayır:
    1. Risk kilidini aktivləşdirir.
    2. Gözləyən bütün sifarişləri ləğv edir.
    3. Hadisəni jurnallara və risk_events cədvəlinə yazır.
    4. Telegram vasitəsilə bildiriş göndərir.
    """
    # 1. Risk kilidini aktivləşdir
    set_risk_lock(True)
    
    # 2. Gözləyən sifarişləri ləğv et
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    UPDATE orders
    SET status = 'CANCELLED',
        reason = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE status = 'PENDING'
    """, (f"EMERGENCY STOP: {reason}",))
    
    cancelled_count = cursor.rowcount
    conn.commit()
    conn.close()
    
    # 3. Hesab vəziyyətini al və qeyd apar
    state = get_full_account_state()
    hwm = state["high_water_mark"]
    balance = state["balance"]
    drawdown_pct = ((hwm - balance) / hwm) * 100 if hwm > 0 else 0
    
    log_risk_event(
        event_type="EMERGENCY_STOP",
        details=f"Təcili dayandırma icra edildi. Səbəb: {reason}. Ləğv edilmiş sifarişlər: {cancelled_count}",
        capital_at_event=balance,
        high_water_mark=hwm,
        drawdown_percent=drawdown_pct
    )
    
    log_system_event(
        level="CRITICAL",
        source="EMERGENCY_STOP",
        message=f"SİSTEM DAYANDIRILDI: {reason}"
    )
    
    # 4. Telegram bildirişi
    msg = (
        f"🚨 **TƏCİLİ DAYANDIRMA (EMERGENCY STOP)**\n\n"
        f"Səbəb: {reason}\n"
        f"Risk Kilidi: AKTİV\n"
        f"Ləğv edilmiş sifarişlər: {cancelled_count}\n"
        f"Cari Balans: {balance:.2f} AZN"
    )
    send_telegram_message(msg)
    
    return {
        "status": "STOPPED",
        "cancelled_orders": cancelled_count,
        "reason": reason
    }


def release_emergency_lock(confirmation_code=None):
    """
    Risk kilidini açır (yalnız istifadəçi təsdiqi ilə).
    """
    # Gələcəkdə burada təhlükəsizlik kodu yoxlanıla bilər
    set_risk_lock(False)
    
    log_system_event(
        level="WARNING",
        source="EMERGENCY_STOP",
        message="Risk kilidi istifadəçi tərəfindən açıldı."
    )
    
    send_telegram_message("🔓 Risk kilidi açıldı. Bot fəaliyyətini davam etdirə bilər.")
    
    return True
