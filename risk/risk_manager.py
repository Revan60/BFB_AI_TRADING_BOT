from config import MAX_DRAWDOWN
from database.account import get_full_account_state, set_risk_lock
from database.db import log_risk_event, update_high_water_mark
from risk.daily_limits import check_daily_loss
from risk.position_limits import check_position_limit


def calculate_drawdown_limit(high_water_mark):
    """
    Pik kapitala əsasən dinamik drawdown limitini hesablayır.
    Məsələn: HWM = 1200 AZN, Max Drawdown = 5% -> Limit = 1140 AZN
    """
    return high_water_mark * (1 - MAX_DRAWDOWN)


def check_risk_lock(current_total_capital):
    """
    Dinamik 5% drawdown limitini yoxlayır və lazım gələrsə risk kilidini aktivləşdirir.
    """
    account_state = get_full_account_state()
    hwm = account_state["high_water_mark"]
    
    # Pik kapitalı yenilə (əgər cari kapital daha yüksəkdirsə)
    if current_total_capital > hwm:
        hwm = update_high_water_mark(current_total_capital)
    
    limit = calculate_drawdown_limit(hwm)
    
    if current_total_capital < limit:
        if not account_state["risk_locked"]:
            # İlk dəfə kilidləndikdə qeyd apar
            drawdown_pct = ((hwm - current_total_capital) / hwm) * 100
            set_risk_lock(True)
            log_risk_event(
                event_type="DRAWDOWN_LOCK",
                details=f"Dinamik 5% drawdown həddi aşıldı. Kapital: {current_total_capital:.2f}, Limit: {limit:.2f}",
                capital_at_event=current_total_capital,
                high_water_mark=hwm,
                drawdown_percent=drawdown_pct
            )
        return True
    
    return account_state["risk_locked"]


def get_risk_status(current_total_capital):
    """
    Cari risk statusunu qaytarır: 'LOCKED' və ya 'ACTIVE'
    """
    is_locked = check_risk_lock(current_total_capital)
    return "LOCKED" if is_locked else "ACTIVE"


def advanced_risk_check(capital, position_value, daily_loss):
    """
    Bütün risk limitlərini (daily loss, position limit, drawdown lock) yoxlayır.
    """
    # Əvvəlcə drawdown kilidini yoxla
    account_state = get_full_account_state()
    if account_state["risk_locked"]:
        return False

    if check_daily_loss(daily_loss):
        return False

    if not check_position_limit(capital, position_value):
        return False

    return True
