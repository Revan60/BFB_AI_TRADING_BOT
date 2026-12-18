import os
import unittest
import sqlite3
import threading
from datetime import datetime, timedelta

from config import INITIAL_CAPITAL, MAX_DRAWDOWN, MAX_POSITION_SIZE
from database.db import get_connection, init_database, run_crash_recovery
from database.account import get_full_account_state, set_risk_lock, update_balance
from risk.risk_manager import (
    calculate_drawdown_limit,
    check_risk_lock,
    get_risk_status,
    advanced_risk_check,
    release_risk_lock,
    is_risk_locked,
    audit_risk_percent_change,
)
from trading.portfolio import create_position, calculate_position_value, get_portfolio_summary
from trading.auto_trade import execute_trade
from trading.buy_order import buy_stock
from trading.sell_order import sell_stock
from trading.order_manager import (
    create_order,
    get_pending_orders,
    calculate_leg_commission,
    calculate_round_trip_commission,
    calculate_net_rr,
)
from data.data_validator import validate_market_data
from intelligence.decision_logger import log_decision, get_recent_decisions
from intelligence.ai_engine import evaluate_stock


class TestAuditMandatory(unittest.TestCase):
    def setUp(self):
        """Hər testdən əvvəl bazanı təmizləyib standart vəziyyətə gətiririk."""
        init_database()
        conn = get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM orders")
        c.execute("DELETE FROM trades")
        c.execute("DELETE FROM portfolio")
        c.execute("DELETE FROM positions")
        c.execute("DELETE FROM decisions")
        c.execute("DELETE FROM simulations")
        c.execute("DELETE FROM risk_events")
        c.execute("DELETE FROM system_logs")
        c.execute("DELETE FROM market_data")
        c.execute("DELETE FROM risk_percent_audit")
        c.execute("""
            UPDATE account_state
            SET balance = 1000.0, free_cash = 1000.0, high_water_mark = 1000.0,
                trading_mode = 'DEMO', risk_locked = 0
            WHERE id = 1
        """)
        c.execute("""
            UPDATE settings
            SET risk_percent = 5.0, max_drawdown = 0.05, max_position_size = 100.0,
                commission_rate = 0.003, min_commission_fee = 1.0, min_net_rr = 2.0
            WHERE id = 1
        """)
        conn.commit()
        conn.close()

    def test_01_capital_1000_balance_951_unlocked(self):
        """TEST 1: 1000 AZN kapital, 5% risk limiti. Balans 951 AZN olduqda kilid aktiv olmamalıdır."""
        limit = calculate_drawdown_limit(1000.0)
        self.assertEqual(limit, 950.0)
        is_locked = check_risk_lock(951.0)
        self.assertFalse(is_locked)
        self.assertEqual(get_risk_status(951.0), "ACTIVE")

    def test_02_capital_1000_balance_950_locked(self):
        """TEST 2: Balans 950 AZN olduqda kilid aktivləşməlidir (<= şərti)."""
        is_locked = check_risk_lock(950.0)
        self.assertTrue(is_locked)
        self.assertEqual(get_risk_status(950.0), "LOCKED")
        state = get_full_account_state()
        self.assertTrue(state["risk_locked"])

    def test_03_hwm_1200_limit_is_1140(self):
        """TEST 3: Maksimum kapital 1200 AZN olduqda risk həddi 1140 AZN olmalıdır."""
        limit = calculate_drawdown_limit(1200.0)
        self.assertEqual(limit, 1140.0)

    def test_04_capital_1140_triggers_lock(self):
        """TEST 4: 1140 AZN olduqda risk kilidi aktivləşməlidir."""
        check_risk_lock(1200.0)
        state = get_full_account_state()
        self.assertEqual(state["high_water_mark"], 1200.0)
        
        is_locked = check_risk_lock(1140.0)
        self.assertTrue(is_locked)
        self.assertEqual(get_risk_status(1140.0), "LOCKED")

    def test_05_risk_locked_blocks_buy(self):
        """TEST 5: Risk kilidi aktiv olduqda BUY bloklanmalıdır."""
        set_risk_lock(True)
        res = execute_trade(decision="BUY", symbol="ABB", current_price=1.25, previous_price=1.25)
        self.assertIn("Risk Kilidi Aktivdir", res)

    def test_06_risk_locked_allows_sell(self):
        """TEST 6: Risk kilidi aktiv olduqda SELL mümkün qalmalıdır."""
        create_position("ABB", 10, 1.20)
        set_risk_lock(True)
        res = execute_trade(decision="SELL", symbol="ABB", current_price=1.30, previous_price=1.30)
        self.assertIn("SELL əməliyyatı icra edildi", res)

    def test_07_risk_lock_cancels_pending_buys(self):
        """TEST 7: Risk kilidi aktiv olduqda gözləyən BUY sifarişləri ləğv edilməlidir."""
        order_id = create_order("ABB", "BUY", 10, 1.25, reason="Test Pending")
        pending = get_pending_orders()
        self.assertEqual(len(pending), 1)

        check_risk_lock(950.0)

        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT status FROM orders WHERE id = ?", (order_id,))
        status = c.fetchone()[0]
        conn.close()
        self.assertEqual(status, "CANCELLED")
