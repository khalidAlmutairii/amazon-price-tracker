import requests
from bs4 import BeautifulSoup
import os
import time

# Telegram & ScraperAPI Data
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
SCRAPER_API_KEY = os.getenv("SCRAPER_API_KEY")

# Product to track
items_to_track = [
    {
        "name": "Meta Quest 3S 128GB",
        "url": "https://www.amazon.sa/dp/B0DDK1WM9K/",
        "file_name": "meta_quest_3s.txt"
    }
]

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    requests.post(url, data=payload)

def check_prices():
    print("\nChecking prices via ScraperAPI...")

    for item in items_to_track:
        try:
            payload = {
                "api_key": SCRAPER_API_KEY,
                "url": item["url"]
            }

            response = requests.get(
                "http://api.scraperapi.com/",
                params=payload
            )

            soup = BeautifulSoup(response.content, "html.parser")

            price_element = soup.select_one(
                "span.a-price span.a-price-whole"
            )

            if price_element:

                price_text = (
                    price_element.text
                    .replace("SAR", "")
                    .replace(",", "")
                    .strip()
                )

                current_price = float(
                    "".join(filter(str.isdigit, price_text.split(".")[0]))
                )

                last_price = None

                if os.path.exists(item["file_name"]):
                    with open(item["file_name"], "r") as file:
                        last_price = float(file.read().strip())

                if last_price is None:

                    with open(item["file_name"], "w") as file:
                        file.write(str(current_price))

                    print(
                        f"Initial price saved for {item['name']}: {current_price} SAR"
                    )

                elif current_price != last_price:

                    message = (
                        f"🔔 تنبيه تغير السعر!\n\n"
                        f"📦 المنتج: {item['name']}\n"
                        f"💰 السعر القديم: {last_price} SAR\n"
                        f"💵 السعر الجديد: {current_price} SAR\n\n"
                        f"🔗 {item['url']}"
                    )

                    send_telegram_message(message)

                    print(f"Alert sent for {item['name']}")

                    with open(item["file_name"], "w") as file:
                        file.write(str(current_price))

                else:
                    print(
                        f"No price change for {item['name']} ({current_price} SAR)"
                    )

            else:
                print(f"Could not find price for {item['name']}")

        except Exception as e:
            print(f"Error checking {item['name']}: {e}")


if __name__ == "__main__":
    while True:
        check_prices()
        print("Waiting 10 minutes...\n")
        time.sleep(600)