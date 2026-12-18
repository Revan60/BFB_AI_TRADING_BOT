# BFB (Bakı Fond Birjası) üçün�� watchlist — yalnız real BFB səhmləri
BFB_WATCHLIST = [
    "ABB",
    "PASHA",
    "KAPITAL_BANK",
    "AZERCELL",
    "SOCAR",
]

# Xarici bazar səhmləri (BFB ilə qarışdırılmamalı)
GLOBAL_WATCHLIST = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "TSLA"
]

AZ_WATCHLIST = list(BFB_WATCHLIST)

# Əvvəlki uyğunluq üçün saxlanır (BFB_WATCHLIST istifadə edilməlidir)
ALL_WATCHLIST = list(BFB_WATCHLIST)

WATCHLIST = BFB_WATCHLIST