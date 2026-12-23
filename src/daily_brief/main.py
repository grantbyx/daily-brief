import os
import requests
import feedparser
from datetime import datetime

LOCATION = os.environ.get("WEATHER_LOCATION", "New+York")

def get_weather():
    url = f"https://wttr.in{LOCATION}?format=j1" # uses wttr.in JSON format (no API key needed)
    try:
        res = requests.get(url, timeout=10).json()
        current = res["current_condition"][0]
        today = res["weather"][0]

        desc = current["weatherDesc"][0]["value"]
        temp_f = current["temp_F"]
        high_f = today["maxtempF"]
        low_f = today["mintempF"]

        return f"**{desc}** | Currently {temp_f}°F (High: {high_f}°F / Low: {low_f}°F)"
    except Exception as e:
        return f"Could not fetch weather: {e}"

def get_headlines(feed_url, limit=5):
    feed = feedparser.parse(feed_url)
    items = []
    for entry in feed.entries[:limit]:
        items.append(f"• [{entry.title}]({entry.link})")
    return "\n".join(items)

def main():
    date_string = datetime.now().strftime("%A, %B %d %Y") # Wednesday, December 23 2026
    weather = get_weather()

    ## NPR news headlines
    #world_news = get_headlines("https://npr.org", limit=3)

    print(date_string)

    # send payload
    # to be added later

if __name__ == "__main__":
    main()
