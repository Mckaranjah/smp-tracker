"""Show a readable snapshot of cryptocurrency prices from CoinGecko."""

import requests


API_URL = "https://api.coingecko.com/api/v3/simple/price"
COINS = {
    "bitcoin": "Bitcoin",
    "ethereum": "Ethereum",
    "solana": "Solana",
}


def main():
    """Fetch and print current USD prices and their 24-hour change."""
    params = {
        "ids": ",".join(COINS),
        "vs_currencies": "usd",
        "include_24hr_change": "true",
    }

    try:
        response = requests.get(API_URL, params=params, timeout=15)
        response.raise_for_status()
        prices = response.json()
    except requests.RequestException as error:
        print(f"Could not retrieve cryptocurrency prices: {error}")
        return
    except ValueError:
        print("Could not read the price data returned by CoinGecko.")
        return

    print("Cryptocurrency Prices")
    print("Source: CoinGecko | Currency: USD")
    print("-" * 46)

    found_price = False
    for coin_id, display_name in COINS.items():
        coin = prices.get(coin_id)
        if not isinstance(coin, dict) or not isinstance(coin.get("usd"), (int, float)):
            print(f"{display_name:<12} Price unavailable")
            continue

        found_price = True
        price = coin["usd"]
        change = coin.get("usd_24h_change")
        if isinstance(change, (int, float)):
            change_text = f"{change:+.2f}%"
        else:
            change_text = "Unavailable"

        print(f"{display_name:<12} ${price:,.2f}  |  24-hour change: {change_text}")

    if not found_price:
        print("No price data was available. Please try again later.")


if __name__ == "__main__":
    main()
