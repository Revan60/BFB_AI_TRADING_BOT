PROJECT_NAME = "BFB AI TRADING BOT"

VERSION = "0.1.0"

# Trading Mode
TRADING_MODE = "DEMO"

# Real Trading Protection
REAL_TRADING_ENABLED = False

# Demo Trading Requirements
DEMO_REQUIRED_HOURS = 48

MIN_WIN_RATE = 55.0

MIN_PROFIT = 0.0

# Capital Management
INITIAL_CAPITAL = 1000.0

MAX_POSITION_SIZE = 100.0

# 5% drawdown limiti
MAX_DRAWDOWN = 0.05

# Risk Management
MAX_DAILY_LOSS = 100.0

MAX_POSITION_PERCENT = 30.0

DEFAULT_RISK_PERCENT = 1.0

DEFAULT_STOP_LOSS = 5.0

DEFAULT_TAKE_PROFIT = 20.0

# Beynəlxalq komissiya və Net R:R filtri (Mərhələ 10)
# Komissiya hər ayağa (alış + satış) ayrıca tətbiq olunur:
#   leg = max(amount * COMMISSION_RATE, MIN_COMMISSION_FEE)
# Round-trip komissiya = alış ayağı + satış ayağı.
COMMISSION_RATE = 0.003  # 0.3% — beynəlxalq broker komissiya dərəcəsi (config ilə dəyişilə bilər)
MIN_COMMISSION_FEE = 1.0  # AZN — hər əməliyyat ayağı üçün minimum komissiya haqqı
MIN_NET_RR = 2.0  # Komissiyadan sonra minimum Net R:R (>= 2.0; Net R:R < 2.0 olduqda alış bloklanır)

# Market Safety
MAX_PRICE_CHANGE_PERCENT = 25.0

# Database
DATABASE_NAME = "database/bot_data.db"

# Logging
LOG_FILE = "logs/bot.log"

TELEGRAM_ENABLED = True

TELEGRAM_BOT_TOKEN = "9264993259:AAHklT1fk0i9-EXcg_9b7IajRirwgf5mshc"

TELEGRAM_CHAT_ID = "1789741580"