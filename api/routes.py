from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

from api.authentication import verify_api_token
from config import INITIAL_CAPITAL, PROJECT_NAME, VERSION
from database.account import get_full_account_state
from database.db import get_connection
from database.settings import get_settings, update_settings
from intelligence.decision_logger import get_recent_decisions
from reports.daily_report import generate_daily_report
from reports.performance import (
    calculate_profit,
    calculate_profit_percent,
    get_total_pnl,
    get_total_trades,
    get_win_rate,
    get_winning_trades,
    get_losing_trades,
)
from risk.emergency_stop import execute_emergency_stop, release_emergency_lock
from risk.risk_manager import calculate_drawdown_limit, get_risk_status
from trading.order_manager import (
    get_pending_orders,
    get_commission_params,
    calculate_position_rr_metrics,
)
from trading.portfolio import calculate_position_value, get_detailed_portfolio

router = APIRouter(dependencies=[Depends(verify_api_token)])


class RiskSettingsUpdate(BaseModel):
    risk_percent: Optional[float] = Field(None, ge=0.1, le=100.0, description="Risk faizi (%) 2/3/5/7/10")
    max_drawdown: Optional[float] = Field(None, ge=0.01, le=0.25, description="Maksimum drawdown (0.02–0.10 tövsiyə)")
    max_position_size: Optional[float] = Field(None, gt=0, le=1000.0, description="Bir səhmə maksimum yatırım (AZN)")
    commission_rate: Optional[float] = Field(None, ge=0.0, le=0.1, description="Komissiya dərəcəsi (0.003 = 0.3%)")
    min_commission_fee: Optional[float] = Field(None, ge=0.0, description="Minimum komissiya haqqı (AZN, hər ayaq)")
    min_net_rr: Optional[float] = Field(None, ge=0.0, description="Minimum Net R:R (>= 2.0 tövsiyə)")
    telegram_notifications: Optional[bool] = None


class UnlockRequest(BaseModel):
    confirmation: bool = Field(..., description="Kilidi açmaq üçün açıq təsdiq (true olmalıdır)")


class EmergencyStopRequest(BaseModel):
    reason: str = Field("Mobil tətbiqdən təcili dayandırma", max_length=500)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@router.get("/dashboard", summary="Dashboard — ümumi vəziyyət")
def get_dashboard():
    """Mobil Dashboard ekranı: balans, portfel, kapital, PnL, risk statusu, açıq mövqelər."""
    state = get_full_account_state()
    settings = get_settings()
    portfolio_value = calculate_position_value()
    total_capital = state["balance"] + portfolio_value
    limit = calculate_drawdown_limit(state["high_water_mark"])
    profit = calculate_profit(total_capital, INITIAL_CAPITAL)
    profit_pct = calculate_profit_percent(total_capital, INITIAL_CAPITAL)
    risk_status = get_risk_status(total_capital)

    drawdown_pct = 0.0
    if state["high_water_mark"] > 0 and total_capital < state["high_water_mark"]:
        drawdown_pct = round(((state["high_water_mark"] - total_capital) / state["high_water_mark"]) * 100, 2)

    positions = get_detailed_portfolio()

    # Komissiya parametrləri + ümumi ödənilmiş komissiya (Mərhələ 10)
    commission_params = get_commission_params()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(commission), 0) FROM trades")
    total_commission_row = cursor.fetchone()
    conn.close()
    total_commission = round(total_commission_row[0], 4) if total_commission_row else 0.0

    def _position_payload(p):
        metrics = calculate_position_rr_metrics(p[2], p[3], p[1])
        return {
            "symbol": p[0],
            "quantity": p[1],
            "average_price": round(p[2], 4) if p[2] is not None else 0,
            "current_price": round(p[3], 4) if p[3] is not None else 0,
            "market_value": round(p[4], 2) if p[4] is not None else 0,
            "unrealized_pnl": round(p[5], 2) if p[5] is not None else 0,
            "stop_loss": metrics["stop_loss"],
            "take_profit": metrics["take_profit"],
            "commission": metrics["entry_commission"],
            "entry_commission": metrics["entry_commission"],
            "exit_commission": metrics["exit_commission"],
            "round_trip_commission": metrics["round_trip_commission"],
            "gross_rr": metrics["gross_rr"],
            "net_rr": metrics["net_rr"],
        }

    return {
        "project_name": PROJECT_NAME,
        "version": VERSION,
        "trading_mode": state["trading_mode"],
        "balance": round(state["balance"], 2),
        "free_cash": round(state.get("free_cash", state["balance"]), 2),
        "portfolio_value": round(portfolio_value, 2),
        "total_capital": round(total_capital, 2),
        "high_water_mark": round(state["high_water_mark"], 2),
        "initial_capital": INITIAL_CAPITAL,
        "profit": round(profit, 2),
        "profit_percent": round(profit_pct, 2),
        "drawdown_percent": drawdown_pct,
        "drawdown_limit": round(limit, 2),
        "risk_locked": state["risk_locked"],
        "risk_status": risk_status,
        "max_drawdown": settings["max_drawdown"],
        "risk_percent": settings["risk_percent"],
        "max_position_size": settings["max_position_size"],
        "commission_rate": commission_params["commission_rate"],
        "min_commission_fee": commission_params["min_commission_fee"],
        "min_net_rr": commission_params["min_net_rr"],
        "total_commission": total_commission,
        "open_positions_count": len(positions),
        "positions": [_position_payload(p) for p in positions],
    }


@router.get("/account", summary="Hesab vəziyyəti")
def get_account():
    """Hesab vəziyyəti (balans, sərbəst nağd, pik kapital, rejim, risk kilidi)."""
    state = get_full_account_state()
    return {
        "balance": round(state["balance"], 2),
        "free_cash": round(state.get("free_cash", state["balance"]), 2),
        "high_water_mark": round(state["high_water_mark"], 2),
        "trading_mode": state["trading_mode"],
        "risk_locked": state["risk_locked"],
    }


# ---------------------------------------------------------------------------
# Decisions, Simulations, Performance
# ---------------------------------------------------------------------------

@router.get("/decisions", summary="AI qərarları")
def get_decisions(limit: int = Query(20, ge=1, le=200), symbol: Optional[str] = Query(None)):
    """AI qərarları (Azərbaycan dilində izahları ilə)."""
    if symbol:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT symbol, decision, confidence, reason, rsi, macd, news_signal, risk_status, created_at
            FROM decisions WHERE symbol = ? ORDER BY created_at DESC, id DESC LIMIT ?
        """, (symbol.upper(), limit))
        rows = cursor.fetchall()
        conn.close()
    else:
        rows = get_recent_decisions(limit=limit)

    return {
        "count": len(rows),
        "decisions": [
            {
                "symbol": r[0],
                "decision": r[1],
                "confidence": round(r[2], 2) if r[2] is not None else 0,
                "reason": r[3],
                "rsi": r[4],
                "macd": r[5],
                "news_signal": r[6],
                "risk_status": r[7],
                "created_at": r[8],
            }
            for r in rows
        ],
    }


@router.get("/simulations", summary="Ssenari simulyasiyaları")
def get_simulations(limit: int = Query(20, ge=1, le=200), symbol: Optional[str] = Query(None)):
    """Son Monte Carlo / trend ssenari simulyasiya nəticələri."""
    conn = get_connection()
    cursor = conn.cursor()
    if symbol:
        cursor.execute("""
            SELECT symbol, current_price, bullish_target, sideways_target, bearish_target,
                   best_scenario, win_probability, risk_reward_ratio, simulated_at
            FROM simulations WHERE symbol = ? ORDER BY simulated_at DESC, id DESC LIMIT ?
        """, (symbol.upper(), limit))
    else:
        cursor.execute("""
            SELECT symbol, current_price, bullish_target, sideways_target, bearish_target,
                   best_scenario, win_probability, risk_reward_ratio, simulated_at
            FROM simulations ORDER BY simulated_at DESC, id DESC LIMIT ?
        """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return {
        "count": len(rows),
        "simulations": [
            {
                "symbol": r[0],
                "current_price": round(r[1], 4) if r[1] is not None else 0,
                "bullish_target": r[2],
                "sideways_target": r[3],
                "bearish_target": r[4],
                "best_scenario": r[5],
                "win_probability": r[6],
                "risk_reward_ratio": r[7],
                "simulated_at": r[8],
            }
            for r in rows
        ],
    }


@router.get("/performance", summary="Performans göstəriciləri")
def get_performance():
    """Ümumi PnL, uğur nisbəti, bağlı əqdlərin sayısı."""
    total_capital = get_full_account_state()["balance"] + calculate_position_value()
    return {
        "initial_capital": INITIAL_CAPITAL,
        "total_capital": round(total_capital, 2),
        "profit": round(calculate_profit(total_capital, INITIAL_CAPITAL), 2),
        "profit_percent": round(calculate_profit_percent(total_capital, INITIAL_CAPITAL), 2),
        "realized_pnl": get_total_pnl(),
        "total_closed_trades": get_total_trades(),
        "winning_trades": get_winning_trades(),
        "losing_trades": get_losing_trades(),
        "win_rate": get_win_rate(),
        "demo_required_hours": 48,
    }

# ---------------------------------------------------------------------------
# Portfolio, Trades, Orders
# ---------------------------------------------------------------------------

@router.get("/portfolio", summary="Portfel — açıq mövqelər")
def get_portfolio():
    """Açıq mövqelərin detallı siyahısı."""
    positions = get_detailed_portfolio()
    total_value = calculate_position_value()
    unrealized = sum((p[5] or 0) for p in positions)
    return {
        "portfolio_value": round(total_value, 2),
        "unrealized_pnl": round(unrealized, 2),
        "positions": [
            {
                "symbol": p[0],
                "quantity": p[1],
                "average_price": round(p[2], 4) if p[2] is not None else 0,
                "current_price": round(p[3], 4) if p[3] is not None else 0,
                "market_value": round(p[4], 2) if p[4] is not None else 0,
                "unrealized_pnl": round(p[5], 2) if p[5] is not None else 0,
            }
            for p in positions
        ],
    }


@router.get("/trades", summary="Əməliyyat tarixçəsi")
def get_trades(limit: int = Query(50, ge=1, le=500), symbol: Optional[str] = Query(None)):
    """İcra edilmiş əməliyyatlar (trades cədvəli), ən yenidən köhnəyə."""
    conn = get_connection()
    cursor = conn.cursor()
    # gross_rr/net_rr köhnə bazada olmaya bilər — sütunları yoxlayıb uyğun sorğu qururuq
    cursor.execute("PRAGMA table_info(trades)")
    trade_cols = [c[1] for c in cursor.fetchall()]
    rr_select = (
        "gross_rr, net_rr" if ("gross_rr" in trade_cols and "net_rr" in trade_cols)
        else "0 AS gross_rr, 0 AS net_rr"
    )
    if symbol:
        cursor.execute(f"""
            SELECT id, symbol, trade_type, quantity, price, pnl, commission, trade_time,
                   {rr_select}
            FROM trades WHERE symbol = ? ORDER BY trade_time DESC, id DESC LIMIT ?
        """, (symbol.upper(), limit))
    else:
        cursor.execute(f"""
            SELECT id, symbol, trade_type, quantity, price, pnl, commission, trade_time,
                   {rr_select}
            FROM trades ORDER BY trade_time DESC, id DESC LIMIT ?
        """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return {
        "count": len(rows),
        "trades": [
            {
                "id": r[0],
                "symbol": r[1],
                "trade_type": r[2],
                "quantity": r[3],
                "price": round(r[4], 4) if r[4] is not None else 0,
                "pnl": round(r[5], 2) if r[5] is not None else 0,
                "commission": round(r[6], 4) if r[6] is not None else 0,
                "trade_time": r[7],
                "gross_rr": round(r[8], 4) if len(r) > 8 and r[8] is not None else 0,
                "net_rr": round(r[9], 4) if len(r) > 9 and r[9] is not None else 0,
            }
            for r in rows
        ],
    }


@router.get("/orders", summary="Sifarişlər")
def get_orders(status: Optional[str] = Query(None, description="PENDING/FILLED/CANCELLED/FAILED"),
               limit: int = Query(50, ge=1, le=500)):
    """Sifarişlər cədvəli; status verilməzsə yalnız gözləyənlər (PENDING)."""
    if status:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(orders)")
        order_cols = [c[1] for c in cursor.fetchall()]
        rr_select = (
            "commission, gross_rr, net_rr"
            if all(c in order_cols for c in ("commission", "gross_rr", "net_rr"))
            else "0 AS commission, 0 AS gross_rr, 0 AS net_rr"
        )
        cursor.execute(f"""
            SELECT id, symbol, order_type, quantity, price, status, reason, created_at, updated_at,
                   {rr_select}
            FROM orders WHERE status = ? ORDER BY created_at DESC, id DESC LIMIT ?
        """, (status.upper(), limit))
        rows = cursor.fetchall()
        conn.close()
    else:
        raw = get_pending_orders()
        # raw: id, symbol, order_type, quantity, price, created_at, commission, gross_rr, net_rr
        rows = [
            (r[0], r[1], r[2], r[3], r[4], "PENDING", None, r[5], None,
             r[6] if len(r) > 6 else 0, r[7] if len(r) > 7 else 0, r[8] if len(r) > 8 else 0)
            for r in raw
        ]

    return {
        "count": len(rows),
        "orders": [
            {
                "id": r[0],
                "symbol": r[1],
                "order_type": r[2],
                "quantity": r[3],
                "price": round(r[4], 4) if r[4] is not None else 0,
                "status": r[5],
                "reason": r[6],
                "created_at": r[7],
                "updated_at": r[8],
                "commission": round(r[9], 4) if len(r) > 9 and r[9] is not None else 0,
                "gross_rr": round(r[10], 4) if len(r) > 10 and r[10] is not None else 0,
                "net_rr": round(r[11], 4) if len(r) > 11 and r[11] is not None else 0,
            }
            for r in rows
        ],
    }


# ---------------------------------------------------------------------------
# Risk, Settings, Emergency Stop
# ---------------------------------------------------------------------------

@router.get("/risk", summary="Risk vəziyyəti")
def get_risk():
    """Dinamik drawdown, limit, kilid statusu və risk hadisələri tarixçəsi."""
    state = get_full_account_state()
    settings = get_settings()
    total_capital = state["balance"] + calculate_position_value()
    limit_value = calculate_drawdown_limit(state["high_water_mark"])
    status = get_risk_status(total_capital)

    dd_pct = 0.0
    if state["high_water_mark"] > 0 and total_capital < state["high_water_mark"]:
        dd_pct = round(((state["high_water_mark"] - total_capital) / state["high_water_mark"]) * 100, 2)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT event_type, details, capital_at_event, high_water_mark, drawdown_percent, timestamp
        FROM risk_events ORDER BY timestamp DESC, id DESC LIMIT 20
    """)
    events = cursor.fetchall()
    conn.close()

    commission_params = get_commission_params()
    conn2 = get_connection()
    cursor2 = conn2.cursor()
    cursor2.execute("SELECT COALESCE(SUM(commission), 0) FROM trades")
    tc_row = cursor2.fetchone()
    conn2.close()
    total_commission_risk = round(tc_row[0], 4) if tc_row else 0.0

    return {
        "risk_status": status,
        "risk_locked": state["risk_locked"],
        "total_capital": round(total_capital, 2),
        "high_water_mark": round(state["high_water_mark"], 2),
        "drawdown_limit": round(limit_value, 2),
        "drawdown_percent": dd_pct,
        "max_drawdown": settings["max_drawdown"],
        "risk_percent": settings["risk_percent"],
        "max_position_size": settings["max_position_size"],
        "commission_rate": commission_params["commission_rate"],
        "min_commission_fee": commission_params["min_commission_fee"],
        "min_net_rr": commission_params["min_net_rr"],
        "total_commission": total_commission_risk,
        "recent_events": [
            {
                "event_type": e[0],
                "details": e[1],
                "capital_at_event": round(e[2], 2) if e[2] is not None else 0,
                "high_water_mark": round(e[3], 2) if e[3] is not None else 0,
                "drawdown_percent": round(e[4], 2) if e[4] is not None else 0,
                "timestamp": e[5],
            }
            for e in events
        ],
    }


@router.get("/settings", summary="Cari ayarlar")
def get_current_settings():
    return get_settings()


@router.put("/settings", summary="Risk ayarlarını yenilə")
def update_current_settings(payload: RiskSettingsUpdate):
    """
    Mobil tətbiqdən risk faizi / max drawdown / max mövqe ölçüsü dəyişikliyini yazır.
    Qızıl Qayda (PLAN §4): kilid aktivdirsə, faizi artırmaq kilidi AVTOMATİK AÇMIR —
    kilid yalnız ayrıca təsdiq (/risk/unlock) ilə açılır.
    """
    updated = update_settings(
        risk_percent=payload.risk_percent,
        max_drawdown=payload.max_drawdown,
        max_position_size=payload.max_position_size,
        commission_rate=payload.commission_rate,
        min_commission_fee=payload.min_commission_fee,
        min_net_rr=payload.min_net_rr,
        telegram_notifications=payload.telegram_notifications,
    )
    return {
        "message": "Risk ayarları yeniləndi.",
        "settings": updated,
        "note": "Əgər risk kilidi aktivdirsə, bu dəyişiklik kilidi açmır; kilidi açmaq üçün təsdiq lazımdır.",
    }



# ---------------------------------------------------------------------------
# Reports, Market, News
# ---------------------------------------------------------------------------

@router.get("/reports/daily", summary="Bugünkü gündəlik hesabat")
def get_today_report():
    """Bugünkü hesabatı generasiya edib (və arxivləyib) qaytarır."""
    report = generate_daily_report(initial_capital=INITIAL_CAPITAL)
    return {
        "report_date": date.today().isoformat(),
        "report": report,
    }


@router.get("/reports/daily/history", summary="Hesabat arxivi")
def get_daily_history(limit: int = Query(30, ge=1, le=365)):
    """daily_reports cədvəlindən son hesabatlar (arxiv)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT report_date, initial_capital, current_capital, total_trades, win_count,
               loss_count, win_rate, total_pnl, max_drawdown, report_content, created_at
        FROM daily_reports ORDER BY report_date DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return {
        "count": len(rows),
        "reports": [
            {
                "report_date": r[0],
                "initial_capital": r[1],
                "current_capital": round(r[2], 2) if r[2] is not None else 0,
                "total_trades": r[3],
                "win_count": r[4],
                "loss_count": r[5],
                "win_rate": r[6],
                "total_pnl": round(r[7], 2) if r[7] is not None else 0,
                "max_drawdown": r[8],
                "report_content": r[9],
                "created_at": r[10],
            }
            for r in rows
        ],
    }


@router.get("/market/prices", summary="Son bazar qiymətləri")
def get_market_prices(symbol: Optional[str] = Query(None), limit: int = Query(50, ge=1, le=500)):
    """market_data cədvəlindən ən son qiymətlər; symbol verilsə tarixcə qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    if symbol:
        cursor.execute("""
            SELECT symbol, price, change_percent, volume, bid, ask, recorded_at
            FROM market_data WHERE symbol = ? ORDER BY recorded_at DESC, id DESC LIMIT ?
        """, (symbol.upper(), limit))
    else:
        cursor.execute("""
            SELECT symbol, price, change_percent, volume, bid, ask, recorded_at
            FROM market_data ORDER BY recorded_at DESC, id DESC LIMIT ?
        """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return {
        "count": len(rows),
        "prices": [
            {
                "symbol": r[0],
                "price": r[1],
                "change_percent": r[2],
                "volume": r[3],
                "bid": r[4],
                "ask": r[5],
                "recorded_at": r[6],
            }
            for r in rows
        ],
    }


@router.get("/news", summary="Son xəbərlər")
def get_news(limit: int = Query(20, ge=1, le=200)):
    """news cədvəlindən ən son rəsmi xəbərlər (cədvəl/yoxdursa boş siyahı)."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='news'")
        if cursor.fetchone() is None:
            conn.close()
            return {"count": 0, "news": []}
        cursor.execute("PRAGMA table_info(news)")
        cols = [c[1] for c in cursor.fetchall()]
        cursor.execute("SELECT * FROM news ORDER BY rowid DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        news_list = [dict(zip(cols, row)) for row in rows]
        conn.close()
        return {"count": len(news_list), "news": news_list}
    except Exception:
        try:
            conn.close()
        except Exception:
            pass
        return {"count": 0, "news": []}

@router.post("/risk/unlock", summary="Risk kilidini aç (təsdiq ilə)")
def unlock_risk(payload: UnlockRequest):
    """Kilidi yalnız açıq istifadəçi təsdiqi (confirmation=true) ilə açır (PLAN §4)."""
    if not payload.confirmation:
        raise HTTPException(status_code=400, detail="Kilidi açmaq üçün 'confirmation': true göndərilməlidir.")
    release_emergency_lock()
    state = get_full_account_state()
    return {
        "message": "Risk kilidi istifadəçi təsdiqi ilə açıldı.",
        "risk_locked": state["risk_locked"],
    }


@router.post("/risk/emergency-stop", summary="Təcili dayandırma")
def emergency_stop(payload: EmergencyStopRequest):
    """Sistemi dərhal bloklayır: kilid + gözləyən sifarişlərin ləğvi + Telegram bildirişi."""
    result = execute_emergency_stop(reason=payload.reason)
    return {
        "message": "Təcili dayandırma icra edildi.",
        "status": result.get("status"),
        "cancelled_orders": result.get("cancelled_orders"),
        "reason": payload.reason,
    }

