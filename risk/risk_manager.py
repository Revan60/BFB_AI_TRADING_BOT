import threading
from config import MAX_DRAWDOWN
from database.account import get_full_account_state, set_risk_lock
from database.db import get_connection, log_risk_event, update_high_water_mark, log_system_event
from risk.daily_limits import check_daily_loss
from risk.position_limits import check_position_limit

_risk_lock = threading.RLock()
_pending_buy_guard = threading.Lock()


def calculate_drawdown_limit(high_water_mark, risk_percent=None):
    """
    Pik kapitala əsasən dinamik drawdown limitini hesablayır.
    Məsələn: HWM = 1200 AZN, Risk % = 5 -> Limit = 1140 AZN
    """
    if risk_percent is None:
        risk_percent = MAX_DRAWDOWN * 100
    return high_water_mark * (1 - risk_percent / 100.0)


def check_risk_lock(current_total_capital):
    """
    Dinamik drawdown limitini yoxlayır və lazım gələrsə risk kilidini aktivləşdirir.
    Thread-safe: RLock ilə qorunur.
    <= operatoru istifadə olunur (həddə.points roduqda da kilid aktiv olur).
    """
    with _risk_lock:
        account_state = get_full_account_state()
        hwm = account_state["high_water_mark"]

        # Pik kapitalı yenilə (əgər cari kapital daha yüksəkdirsə)
        if current_total_capital > hwm:
            hwm = update_high_water_mark(current_total_capital)

        # Risk percent settings-dən alınır
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT risk_percent FROM settings WHERE id = 1")
        row = cursor.fetchone()
        conn.close()
        risk_pct = row[0] if row and row[0] is not None else MAX_DRAWDOWN * 100

        limit = calculate_drawdown_limit(hwm, risk_pct)
    
    if current_total_capital <= limit:
        if not account_state["risk_locked"]:
            # İlk dəfə kilidləndikdə qeyd apar
            drawdown_pct = ((hwm - current_total_capital) / hwm) * 100
            set_risk_lock(True)
            log_risk_event(
                event_type="DRAWDOWN_LOCK",
                details=f"Dinamik {risk_pct}% drawdown həddi aşıldı. Kapital: {current_total_capital:.2f}, Limit: {limit:.2f}",
                capital_at_event=current_total_capital,
                high_water_mark=hwm,
                drawdown_percent=drawdown_pct
            )
            # BLOKLA Gözləyən BUY əməliyyatlarını
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, order_type, status FROM orders WHERE status = 'PENDING' AND order_type = 'BUY'")
            for row in cursor.fetchall():
                cursor.execute(
                    "UPDATE orders SET status = 'CANCELLED', reason = 'Risk kilidi aktifldı: BUY əməliyyatı bloklanma', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (row[0],)
                )
            conn.commit()
            log_system_event("INFO", "RISK_LOCK", f"RISK_LOCK_ACTIVATED | Gözləyən BUY sifarişləri ({cursor.rowcount}) ləğv edildi.")
        return True
    
    return account_state["risk_locked"]


def get_risk_status(current_total_capital):
    """
    Cari risk statusunu qaytarır: 'LOCKED' və ya 'ACTIVE'
    """
    is_locked = check_risk_lock(current_total_capital)
    return "LOCKED" if is_locked else "ACTIVE"


def check_net_rr_filter(entry_price, stop_loss, take_profit, quantity=None,
                        round_trip_commission=None, min_net_rr=None):
    """
    Komissiyadan sonra Net R:R filtri (Mərhələ 10).

    Qaytarır: (keçdi: bool, net_rr: float, gross_rr: float)
    - gross_rr: komissiyasız Risk/Gəlir nisbəti
    - net_rr:   (take_profit - entry - roundtrip/qty) / (entry - stop_loss + roundtrip/qty)

    Təkər-təkər import çəngələri yoxdur: hesablamalar trading.order_manager-dadır,
    burada isə yalnız lazy import istifadə olunur (tsiklik importdan qaçmaq üçün).
    """
    from trading.order_manager import (
        calculate_net_rr,
        calculate_risk_reward,
        get_commission_params,
    )

    threshold = get_commission_params()["min_net_rr"] if min_net_rr is None else min_net_rr
    gross_rr = calculate_risk_reward(entry_price, stop_loss, take_profit)
    net_rr = calculate_net_rr(
        entry_price, stop_loss, take_profit,
        quantity=quantity,
        round_trip_commission=round_trip_commission,
    )
    return net_rr >= threshold, net_rr, gross_rr


def release_risk_lock(user_id, confirmation_code=None):
    """
    Risk kilidini açır — YALNIZ autentifikasiya edilmiş istifadəçi və
    açıq təsdiqlənmiş əməliyyat ilə. Bot restart-etdən sonra
    kilid bazadan bərpa olunur, avtomatik açılmır.
    """
    with _risk_lock:
        set_risk_lock(False)
        log_system_event("WARNING", "RISK_LOCK", f"RISK_LOCK_RELEASED | İstifadəçi: {user_id} | Təsdiq kodu: {confirmation_code or 'N/A'}")
        log_risk_event(
            event_type="DRAWDOWN_UNLOCK",
            details=f"Risk kilidi istifadəçi tərəfindən açıldı. İstifadəçi: {user_id}",
            capital_at_event=get_full_account_state()["balance"],
            high_water_mark=get_full_account_state()["high_water_mark"],
            drawdown_percent=0.0
        )
        return True


def is_risk_locked():
    """
    Cari risk kilidi vəziyyətini bazadan oxyar.
    """
    state = get_full_account_state()
    return bool(state.get("risk_locked", False))


def audit_risk_percent_change(old_percent, new_percent, changed_by, reason=""):
    """
    Risk faizinin dəyişdirilməsi qeyd edilir.
    5%-dən 7%-ə dəyişdirilməsi kilidi avtomatik açMAMALIDIR.
    """
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS risk_percent_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                old_percent REAL NOT NULL,
                new_percent REAL NOT NULL,
                changed_by TEXT NOT NULL,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reason TEXT
            )
        """)
        conn.execute(
            """
            INSERT INTO risk_percent_audit (old_percent, new_percent, changed_by, reason)
            VALUES (?, ?, ?, ?)
            """,
            (old_percent, new_percent, changed_by, reason)
        )
        conn.commit()
    except Exception:
        pass
    finally:
        conn.close()
    log_system_event("INFO", "RISK_AUDIT", f"Risk faizi dəyişdirildi: {old_percent}% -> {new_percent}% | İstifadəçi: {changed_by} | Səbəb: {reason}")


def advanced_risk_check(capital, position_value, daily_loss,
                        entry_price=None, stop_loss=None, take_profit=None,
                        quantity=None, round_trip_commission=None, net_rr=None,
                        min_net_rr=None):
    """
    Bütün risk limitlərini (daily loss, position limit, drawdown lock) yoxlayır.
    Atomik mexanizmlə qorunur.

    Əlavə (optional) Net R:R filtri (Mərhələ 10):
    - entry_price/stop_loss/take_profit verildikdə, köhnə çağırışlar (3 arqument)
      tam geriyə uyğun qalır, filter yalnız tam məlumat olduqda işləyir.
    - net_rr birbaşa verildikdə yenidən hesab yoxlanılmır, yalnız həmin
      dəyər min_net_rr (default 2.0, settings/config-dən) ilə müqayisə olunur.
    risk_locked (dinamik 5% HWM, <=950 AZN) qaydası DƏYİŞMƏZ qorunur.
    """
    with _risk_lock:
        account_state = get_full_account_state()
        if account_state["risk_locked"]:
            return False

        if check_daily_loss(daily_loss):
            return False

        if not check_position_limit(capital, position_value):
            return False

        # Net R:R filtri (yalnız tam qiymət məlumatı yaxud hazır net_rr olduqda)
        if net_rr is not None:
            from trading.order_manager import get_commission_params
            threshold = get_commission_params()["min_net_rr"] if min_net_rr is None else min_net_rr
            if net_rr < threshold:
                return False
        elif entry_price is not None and stop_loss is not None and take_profit is not None:
            passed, _net, _gross = check_net_rr_filter(
                entry_price, stop_loss, take_profit,
                quantity=quantity,
                round_trip_commission=round_trip_commission,
                min_net_rr=min_net_rr,
            )
            if not passed:
                return False

        return True
