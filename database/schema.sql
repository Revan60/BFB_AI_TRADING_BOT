-- =====================================================================
-- BFB SÜNİ İNTELLEKT TİCARƏT BOTU — MƏLUMAT BAZASI SXEMİ (SQLite)
-- Fayl: database/schema.sql
-- =====================================================================

-- 1. Hesab Vəziyyəti (Balans, Nağd pul, Pik Kapital, Risk Kilidi)
CREATE TABLE IF NOT EXISTS account_state (
    id INTEGER PRIMARY KEY,
    balance REAL NOT NULL DEFAULT 1000.0,
    free_cash REAL NOT NULL DEFAULT 1000.0,
    high_water_mark REAL NOT NULL DEFAULT 1000.0,
    trading_mode TEXT NOT NULL DEFAULT 'DEMO',
    risk_locked INTEGER NOT NULL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Sistem və Risk Ayarları
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY,
    risk_percent REAL DEFAULT 5.0,
    max_drawdown REAL DEFAULT 0.05,
    max_position_size REAL DEFAULT 100.0,
    commission_rate REAL DEFAULT 0.003,
    min_commission_fee REAL DEFAULT 1.0,
    min_net_rr REAL DEFAULT 2.0,
    telegram_notifications INTEGER DEFAULT 1,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Portfel Cədvəli (Köhnə kodlarla tam uyğunluq üçün)
CREATE TABLE IF NOT EXISTS portfolio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL UNIQUE,
    quantity REAL NOT NULL DEFAULT 0,
    average_price REAL NOT NULL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Detallı Mövqelər (Genişləndirilmiş real vaxt izləmə)
CREATE TABLE IF NOT EXISTS positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL UNIQUE,
    quantity REAL NOT NULL DEFAULT 0,
    average_price REAL NOT NULL DEFAULT 0,
    current_price REAL DEFAULT 0,
    market_value REAL DEFAULT 0,
    unrealized_pnl REAL DEFAULT 0,
    stop_loss REAL DEFAULT 0,
    take_profit REAL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Sifarişlər Cədvəli (Gözləyən, İcra olunmuş, Ləğv edilmiş)
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    order_type TEXT NOT NULL,               -- 'BUY' və ya 'SELL'
    quantity REAL NOT NULL,
    price REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING', -- 'PENDING', 'FILLED', 'CANCELLED', 'FAILED', 'RECOVERED_CANCELLED'
    commission REAL DEFAULT 0,                -- Tək ayaq komissiyası (alış/satış) AZN
    gross_rr REAL DEFAULT 0,                  -- Komissiyasız (gross) Risk/Gəlir nisbəti
    net_rr REAL DEFAULT 0,                    -- Round-trip komissiyadan sonra Net R:R
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Əməliyyat Tarixçəsi (İcra olunmuş əqdlər)
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    trade_type TEXT NOT NULL,               -- 'BUY' və ya 'SELL'
    quantity REAL NOT NULL,
    price REAL NOT NULL,
    pnl REAL DEFAULT 0,
    commission REAL DEFAULT 0,                -- Ayaq komissiyası (AZN): BUY=alış, SELL=satış ayağı; SUM()=ümumi ödənilmiş komissiya
    gross_rr REAL DEFAULT 0,                  -- Komissiyasız (gross) Risk/Gəlir nisbəti
    net_rr REAL DEFAULT 0,                    -- Komissiyadan sonra Net R:R (alış qərarı anında hesablanmış dəyər)
    trade_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. AI Qərar Qeydiyyatı (Azərbaycan dilində izahlar ilə)
CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    decision TEXT NOT NULL,                 -- 'BUY', 'SELL', 'HOLD', 'NO TRADE'
    confidence REAL DEFAULT 0,
    reason TEXT,                            -- Qərarın Azərbaycan dilində səbəbi
    rsi REAL,
    macd REAL,
    news_signal TEXT DEFAULT 'NEUTRAL',
    risk_status TEXT DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Qrafik və Xəbər Ssenari Simulyasiyaları (Monte Carlo / Trend)
CREATE TABLE IF NOT EXISTS simulations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    current_price REAL NOT NULL,
    bullish_target REAL,
    sideways_target REAL,
    bearish_target REAL,
    best_scenario TEXT,                     -- 'BULLISH', 'SIDEWAYS', 'BEARISH'
    win_probability REAL,
    risk_reward_ratio REAL,
    simulated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Bazar Məlumatları Arxivi
CREATE TABLE IF NOT EXISTS market_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    price REAL NOT NULL,
    change_percent REAL DEFAULT 0,
    volume REAL DEFAULT 0,
    bid REAL DEFAULT 0,
    ask REAL DEFAULT 0,
    source TEXT DEFAULT 'UNKNOWN',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. Gündəlik Avtomatik Hesabatlar
CREATE TABLE IF NOT EXISTS daily_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_date TEXT NOT NULL UNIQUE,
    initial_capital REAL NOT NULL,
    current_capital REAL NOT NULL,
    total_trades INTEGER DEFAULT 0,
    win_count INTEGER DEFAULT 0,
    loss_count INTEGER DEFAULT 0,
    win_rate REAL DEFAULT 0,
    total_pnl REAL DEFAULT 0,
    max_drawdown REAL DEFAULT 0,
    report_content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 11. Risk Hadisələri və Təhlükəsizlik Kilidləri
CREATE TABLE IF NOT EXISTS risk_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,               -- 'DRAWDOWN_LOCK', 'DRAWDOWN_UNLOCK', 'ORDER_BLOCKED', 'EMERGENCY_STOP'
    details TEXT NOT NULL,
    capital_at_event REAL NOT NULL,
    high_water_mark REAL NOT NULL,
    drawdown_percent REAL NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 12. Sistem və Xəta Jurnalları
CREATE TABLE IF NOT EXISTS system_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level TEXT NOT NULL,                    -- 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
    source TEXT NOT NULL,                   -- Modulun adı
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 13. Risk Faizi Dəyişikliyi Auditi
CREATE TABLE IF NOT EXISTS risk_percent_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    old_percent REAL NOT NULL,
    new_percent REAL NOT NULL,
    changed_by TEXT NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason TEXT
);

-- İndekslər (Sürətli axtarış və təhlükəsizlik üçün)
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);
CREATE INDEX IF NOT EXISTS idx_decisions_symbol ON decisions(symbol);
CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol);
CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(level);
