AZ_BONDS = [
    "ABB_BOND",
    "MOF_BOND",
    "CBAR_BILL"
]

AZ_STOCKS = [
    "ABB",
    "PASHA",
    "KAPITAL_BANK"
]


def get_az_market_data():

    market_data = {}

    for symbol in AZ_STOCKS:

        market_data[symbol] = {
            "price": None,
            "source": "BFB",
            "status": "WAITING_FOR_DATA_SOURCE"
        }

    for symbol in AZ_BONDS:

        market_data[symbol] = {
            "yield": None,
            "source": "BFB",
            "status": "WAITING_FOR_DATA_SOURCE"
        }

    return market_data