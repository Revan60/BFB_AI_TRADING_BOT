cursor.execute("""
INSERT OR IGNORE INTO account_state
(id, balance, trading_mode)
VALUES
(1, 1000.0, 'DEMO')
""")