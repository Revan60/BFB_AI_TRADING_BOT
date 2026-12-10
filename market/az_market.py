AZ_STOCKS = [
    "ABB",
    "PASHA",
    "KAPITAL_BANK",
    "AZERCELL",
    "SOCAR"
]

AZ_BONDS = [
    "ABB_BOND",
    "MOF_BOND",
    "CBAR_BILL"
]


def get_az_market_data():
    market_data = {}

    for symbol in AZ_STOCKS:
        market_data[symbol] = {
            "symbol": symbol,
            "type": "STOCK",
            "price": None,
            "source": "BFB",
            "market": "AZERBAIJAN",
            "status": "TRACKING"
        }

    for symbol in AZ_BONDS:
        market_data[symbol] = {
            "symbol": symbol,
            "type": "BOND",
            "yield": None,
            "source": "BFB",
            "market": "AZERBAIJAN",
            "status": "TRACKING"
        }

    return market_data


def get_az_stock_list():
    return AZ_STOCKS


def get_az_bond_list():
    return AZ_BONDS


def get_all_az_assets():
    return AZ_STOCKS + AZ_BONDS


def is_az_asset(symbol):
    return symbol in get_all_az_assets()
