import os
from pathlib import Path

import requests
from dotenv import load_dotenv


API_URL = "https://v6.exchangerate-api.com/v6"
BASE_CURRENCY = "KES"
TARGET_CURRENCY = "USD"
AMOUNT = 1000

API_ERRORS = {
    "invalid-key": "The API key is invalid. Check EXCHANGERATE_API_KEY in .env.",
    "inactive-account": "The API account is inactive. Confirm your email address.",
    "quota-reached": "The API request limit was reached. Try again later.",
    "unsupported-code": "One of the requested currency codes is unsupported.",
    "malformed-request": "The API rejected the request format.",
}

load_dotenv(Path(__file__).with_name(".env"))


def convert_currency(base_currency, target_currency, amount):
    api_key = os.getenv("EXCHANGERATE_API_KEY")
    if not api_key:
        print("Missing API key. Add EXCHANGERATE_API_KEY to this folder's .env file.")
        return

    url = (
        f"{API_URL}/{api_key}/pair/"
        f"{base_currency}/{target_currency}/{amount}"
    )

    try:
        response = requests.get(url, timeout=10)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}")
        return

    if response.status_code == 401:
        print("API key is invalid. Check EXCHANGERATE_API_KEY in .env.")
        return
    if response.status_code == 403:
        print("API access is forbidden. Check that your account is active.")
        return
    if response.status_code == 404:
        print("The API endpoint or requested currency pair was not found.")
        return
    if response.status_code == 429:
        print("Too many requests. Wait before trying again.")
        return
    if response.status_code != 200:
        print(f"Unexpected error: HTTP {response.status_code}.")
        return

    try:
        data = response.json()
    except ValueError:
        print("Request failed: the API returned invalid JSON.")
        return

    if not isinstance(data, dict):
        print("Request failed: the API returned an unexpected response.")
        return

    if data.get("result") == "error":
        error_type = data.get("error-type", "unknown")
        message = API_ERRORS.get(error_type, f"ExchangeRate-API error: {error_type}.")
        print(message)
        return

    conversion_rate = data.get("conversion_rate")
    conversion_result = data.get("conversion_result")
    if not isinstance(conversion_rate, (int, float)) or not isinstance(
        conversion_result, (int, float)
    ):
        print("Request failed: the API response is missing conversion details.")
        return

    print("Currency conversion")
    print(f"{amount:,.2f} {base_currency} = {conversion_result:,.2f} {target_currency}")
    print(f"Rate: 1 {base_currency} = {conversion_rate:.6f} {target_currency}")


if __name__ == "__main__":
    convert_currency(BASE_CURRENCY, TARGET_CURRENCY, AMOUNT)