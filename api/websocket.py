import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from database.account import get_full_account_state
from database.db import get_connection
from trading.order_manager import (
    get_commission_params,
    calculate_position_rr_metrics,
)
from trading.portfolio import calculate_position_value, get_detailed_portfolio
from risk.risk_manager import calculate_drawdown_limit

ws_router = APIRouter()


class ConnectionManager:
    """Canlı WebSocket əlaqələrini idarə edir."""
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for conn in list(self.active_connections):
            try:
                await conn.send_json(message)
            except Exception:
                self.disconnect(conn)


manager = ConnectionManager()


@ws_router.websocket("/ws/live")
async def websocket_live_feed(websocket: WebSocket):
    """
    Mobil tətbiq üçün hər 5 saniyədən bir canlı balans, pik kapital,
    risk statusu və açıq mövqelər axınını ötürür.
    """
    await manager.connect(websocket)
    try:
        while True:
            state = get_full_account_state()
            pos_value = calculate_position_value()
            total_capital = state["balance"] + pos_value
            limit = calculate_drawdown_limit(state["high_water_mark"])
            positions = get_detailed_portfolio()

            # Komissiya parametrləri + ümumi ödənilmiş komissiya (Mərhələ 10)
            commission_params = get_commission_params()
            try:
                _conn = get_connection()
                _cur = _conn.cursor()
                _cur.execute("SELECT COALESCE(SUM(commission), 0) FROM trades")
                _tc = _cur.fetchone()
                _conn.close()
                total_commission = round(_tc[0], 4) if _tc else 0.0
            except Exception:
                total_commission = 0.0

            def _ws_position(p):
                metrics = calculate_position_rr_metrics(p[2], p[3], p[1])
                return {
                    "symbol": p[0],
                    "quantity": p[1],
                    "average_price": p[2],
                    "current_price": p[3],
                    "market_value": p[4],
                    "unrealized_pnl": p[5],
                    "stop_loss": metrics["stop_loss"],
                    "take_profit": metrics["take_profit"],
                    "commission": metrics["entry_commission"],
                    "entry_commission": metrics["entry_commission"],
                    "exit_commission": metrics["exit_commission"],
                    "round_trip_commission": metrics["round_trip_commission"],
                    "gross_rr": metrics["gross_rr"],
                    "net_rr": metrics["net_rr"],
                }

            payload = {
                "trading_mode": state["trading_mode"],
                "balance": round(state["balance"], 2),
                "portfolio_value": round(pos_value, 2),
                "total_capital": round(total_capital, 2),
                "high_water_mark": round(state["high_water_mark"], 2),
                "drawdown_limit": round(limit, 2),
                "risk_locked": state["risk_locked"],
                "commission_rate": commission_params["commission_rate"],
                "min_commission_fee": commission_params["min_commission_fee"],
                "min_net_rr": commission_params["min_net_rr"],
                "total_commission": total_commission,
                "positions": [_ws_position(p) for p in positions]
            }
            await websocket.send_json(payload)
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
