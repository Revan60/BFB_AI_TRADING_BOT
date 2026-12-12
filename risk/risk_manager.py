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


def advanced_risk_check(capital, position_value, daily_loss,
                        entry_price=None, stop_loss=None, take_profit=None,
                        quantity=None, round_trip_commission=None, net_rr=None,
                        min_net_rr=None):
    """
    Bütün risk limitlərini (daily loss, position limit, drawdown lock) yoxlayır.

    Əlavə (optional) Net R:R filtri (Mərhələ 10):
    - entry_price/stop_loss/take_profit verildikdə, köhnə çağırışlar (3 arqument)
      tam geriyə uyğun qalır, filter yalnız tam məlumat olduqda işləyir.
    - net_rr birbaşa verildikdə yenidən hesab yoxlanılmır, yalnız həmin
      dəyər min_net_rr (default 2.0, settings/config-dən) ilə müqayisə olunur.
    risk_locked (dinamik 5% HWM, <=950 AZN) qaydası DƏYİŞMƏZ qorunur.
    """
    # Əvvəlcə drawdown kilidini yoxla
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
