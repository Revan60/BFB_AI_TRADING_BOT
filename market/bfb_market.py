import requests
from bs4 import BeautifulSoup


BFB_URL = "https://www.bfb.az/en/market-watch"


def get_all_bfb_stocks():

    try:

        response = requests.get(
            BFB_URL,
            timeout=15,
            headers={
                "User-Agent":
                "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        rows = soup.find_all(
            "div",
            class_="quotes_row"
        )

        stocks = []

        for row in rows:

            ticker_tag = row.find(
                "span",
                class_="quotes_ticker"
            )

            company_tag = row.find(
                "span",
                class_="quotes_company"
            )

            price_tag = row.find(
                "span",
                class_="quotes_price"
            )

            if (
                not ticker_tag
                or not company_tag
                or not price_tag
            ):
                continue

            ticker = (
                ticker_tag
                .get_text(strip=True)
            )

            company = (
                company_tag
                .get_text(strip=True)
            )

            raw_price = (
                price_tag
                .get_text(" ", strip=True)
            )

            price_text = (
                raw_price
                .replace("▲", "")
                .replace("▼", "")
                .replace("–", "")
                .strip()
            )

            try:

                price = float(
                    price_text.split()[0]
                )

            except (ValueError, IndexError):

                continue

            stocks.append({
                "ticker": ticker,
                "company": company,
                "price": price
            })

        return stocks

    except Exception as e:

        print(
            f"BFB Error: {e}"
        )

        return []


def get_bfb_watchlist():

    data = get_all_bfb_stocks()

    return [
        stock["ticker"]
        for stock in data
    ]


def get_bfb_price(symbol):

    data = get_all_bfb_stocks()

    for stock in data:

        if stock["ticker"] == symbol:
            return stock["price"]

    return None