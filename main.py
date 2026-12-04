from logs.logger import write_log
from config import *
from database.account import get_account_info

balance, trading_mode = get_account_info()

print("=" * 50)
print(PROJECT_NAME)
print("=" * 50)

print(f"Versiya: {VERSION}")
print(f"Rejim: {trading_mode}")
print(f"Balans: {balance} AZN")
print(f"Risk Limiti: {MAX_DRAWDOWN_PERCENT}%")

print("\nBFB AI Trading Bot başladı.")
write_log("Bot başladı")