import requests
from config import (
    TELEGRAM_ENABLED,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    INITIAL_CAPITAL
)
from logs.logger import write_log
from database.account import get_full_account_state


def send_telegram_message(message):
    """Telegram botuna mesaj göndərir."""
    if not TELEGRAM_ENABLED:
        write_log("TELEGRAM DISABLED")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    try:
        response = requests.post(url, json=data, timeout=10)
        if response.ok:
            write_log("TELEGRAM MESSAGE SENT")
        else:
            write_log(f"TELEGRAM FAILED STATUS {response.status_code}")
        return response.ok
    except Exception as error:
        write_log(f"TELEGRAM ERROR: {error}")
        print(f"Telegram Error: {error}")
        return False


def handle_telegram_command(command_text):
    """
    Telegram əmrlərini emal edir: /status, /balance, /report, /stop
    """
    cmd = (command_text or "").strip().lower()

    if cmd == "/status":
        from trading.portfolio import calculate_position_value, get_portfolio_summary
        from risk.risk_manager import calculate_drawdown_limit

        state = get_full_account_state()
        pos_val = calculate_position_value()
        total_cap = state["balance"] + pos_val
        limit = calculate_drawdown_limit(state["high_water_mark"])
        positions = get_portfolio_summary()

        reply = (
            f"🤖 BFB AI BOT STATUSU\n"
            f"Rejim: {state['trading_mode']}\n"
            f"Ümumi Kapital: {total_cap:.2f} AZN\n"
            f"Pik Kapital: {state['high_water_mark']:.2f} AZN\n"
            f"5% Risk Limiti: {limit:.2f} AZN\n"
            f"Risk Kilidi: {'AKTİV 🔒' if state['risk_locked'] else 'DEAKTİV ✅'}\n"
            f"Açıq Mövqe Sayı: {len(positions)}"
        )
        send_telegram_message(reply)
        return reply

    elif cmd == "/balance":
        from trading.portfolio import calculate_position_value
        state = get_full_account_state()
        pos_val = calculate_position_value()
        reply = (
            f"💰 BALANS MƏLUMATI\n"
            f"Nağd Balans: {state['balance']:.2f} AZN\n"
            f"Portfel Dəyəri: {pos_val:.2f} AZN\n"
            f"Ümumi Kapital: {(state['balance'] + pos_val):.2f} AZN"
        )
        send_telegram_message(reply)
        return reply

    elif cmd == "/report":
        from reports.daily_report import generate_daily_report
        report = generate_daily_report(initial_capital=INITIAL_CAPITAL)
        send_telegram_message(report)
        return report

    elif cmd == "/stop":
        from risk.emergency_stop import execute_emergency_stop
        res = execute_emergency_stop("Telegram /stop əmri ilə dayandırıldı.")
        return f"Sistem dayandırıldı: {res}"

    else:
        reply = "Mövcud əmrlər: /status, /balance, /report, /stop"
        send_telegram_message(reply)
        return reply


def poll_telegram_commands(last_update_id=None):
    """
    Telegram getUpdates API-dən gələn yeni əmrləri yoxlayır.
    """
    if not TELEGRAM_ENABLED:
        return last_update_id

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    params = {"timeout": 5}
    if last_update_id is not None:
        params["offset"] = last_update_id + 1

    try:
        resp = requests.get(url, params=params, timeout=10)
        if not resp.ok:
            return last_update_id
        data = resp.json()
        for update in data.get("result", []):
            update_id = update["update_id"]
            msg = update.get("message", {})
            chat_id = str(msg.get("chat", {}).get("id", ""))
            text = msg.get("text", "")
            if chat_id == str(TELEGRAM_CHAT_ID) and text.startswith("/"):
                handle_telegram_command(text)
            last_update_id = update_id
    except Exception as e:
        write_log(f"TELEGRAM POLL ERROR: {e}")

    return last_update_id
