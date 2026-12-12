from datetime import date
from database.db import get_connection
from database.account import get_full_account_state
from reports.performance import (
    get_total_pnl,
    get_winning_trades,
    get_losing_trades,
    get_total_trades,
    get_win_rate
)


def generate_daily_report(
    initial_capital=1000.0,
    current_capital=None,
    total_trades=None,
    winning_trades=None,
    losing_trades=None
):
    """
    Azərbaycan dilində ətraflı Gündəlik Hesabat hazırlayır və 'daily_reports' cədvəlinə yazır.
    """
    state = get_full_account_state()
    hwm = state["high_water_mark"]

    conn = get_connection()
    cursor = conn.cursor()

    # Unrealized PnL və komissiya
    cursor.execute("SELECT COALESCE(SUM(unrealized_pnl), 0), COALESCE(SUM(market_value), 0) FROM positions")
    pos_row = cursor.fetchone()
    unrealized_pnl = round(pos_row[0], 2)
    portfolio_val = round(pos_row[1], 2)

    if current_capital is None:
        current_capital = state["balance"] + portfolio_val

    cursor.execute("SELECT COUNT(*) FROM trades WHERE trade_type = 'BUY'")
    buy_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM trades WHERE trade_type = 'SELL'")
    sell_count = cursor.fetchone()[0]

    cursor.execute("SELECT COALESCE(SUM(commission), 0) FROM trades")
    total_commission = round(cursor.fetchone()[0], 4)

    # Ən yaxşı və ən zəif performans göstərən səhmlər
    cursor.execute("""
        SELECT symbol, SUM(pnl) as net_pnl
        FROM trades
        WHERE trade_type = 'SELL'
        GROUP BY symbol
        ORDER BY net_pnl DESC
    """)
    perf_rows = cursor.fetchall()
    best_stock = f"{perf_rows[0][0]} ({perf_rows[0][1]:.2f} AZN)" if perf_rows else "Məlumat yoxdur"
    worst_stock = f"{perf_rows[-1][0]} ({perf_rows[-1][1]:.2f} AZN)" if perf_rows else "Məlumat yoxdur"

    # AI-nin verdiyi son qərarların qısa xülasəsi
    cursor.execute("""
        SELECT symbol, decision, confidence
        FROM decisions
        ORDER BY created_at DESC LIMIT 5
    """)
    recent_decisions = cursor.fetchall()

    realized_pnl = get_total_pnl()
    win_count = winning_trades if winning_trades is not None else get_winning_trades()
    loss_count = losing_trades if losing_trades is not None else get_losing_trades()
    trade_count = total_trades if total_trades is not None else get_total_trades()
    win_rate = get_win_rate()

    max_dd_pct = round(((hwm - current_capital) / hwm) * 100, 2) if hwm > 0 and current_capital < hwm else 0.0
    total_return_pct = round(((current_capital - initial_capital) / initial_capital) * 100, 2) if initial_capital > 0 else 0.0

    decisions_str = "\n".join(
        [f"  • {d[0]}: {d[1]} (Etibarlılıq: {d[2]}%)" for d in recent_decisions]
    ) if recent_decisions else "  • Yeni AI qərarı yoxdur."

    today_str = date.today().isoformat()

    report = f"""
========== GÜNDƏLİK HESABAT ({today_str}) ==========
İlkin Kapital:        {initial_capital:.2f} AZN
Cari Kapital:         {current_capital:.2f} AZN ({total_return_pct:+.2f}%)
Pik Kapital (HWM):    {hwm:.2f} AZN
Maksimum Drawdown:    {max_dd_pct:.2f}%

ƏMƏLİYYATLAR:
- Alışların sayı (BUY):  {buy_count}
- Satışların sayı (SELL): {sell_count}
- Ümumi bağlı əqdlər:    {trade_count}
- Qazanclı / Zərərli:    {win_count} / {loss_count} (Uğur: {win_rate:.2f}%)

MALİYYƏ NƏTİCƏSİ:
- Reallaşmış Mənfəət:    {realized_pnl:.2f} AZN
- Reallaşmamış Mənfəət:  {unrealized_pnl:.2f} AZN
- Komissiya Xərcləri:    {total_commission:.4f} AZN
- Ən Yaxşı Səhm:         {best_stock}
- Ən Zəif Səhm:          {worst_stock}

AI SON QƏRAR XÜLASƏSİ:
{decisions_str}
================================================
""".strip()

    try:
        cursor.execute("""
            INSERT INTO daily_reports
            (report_date, initial_capital, current_capital, total_trades, win_count, loss_count,
             win_rate, total_pnl, max_drawdown, report_content)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(report_date) DO UPDATE SET
                current_capital = excluded.current_capital,
                total_trades = excluded.total_trades,
                win_count = excluded.win_count,
                loss_count = excluded.loss_count,
                win_rate = excluded.win_rate,
                total_pnl = excluded.total_pnl,
                max_drawdown = excluded.max_drawdown,
                report_content = excluded.report_content
        """, (
            today_str, initial_capital, current_capital, trade_count, win_count,
            loss_count, win_rate, realized_pnl, max_dd_pct, report
        ))
        conn.commit()
    except Exception:
        pass
    finally:
        conn.close()

    return report
