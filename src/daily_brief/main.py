import os
#import smtplib
#from email.message import EmailMessage
from datetime import datetime
import requests
import feedparser

# variables
RECIPIENTS = [
    ("grantbyxbe@yahoo.com", "Cincinnati"),
    ("grantbyxbe@yahoo.com", "New+York")
]
NPR_FEED = "https://www.npr.org/rss/rss.php?id=1004"


def get_weather(location: str) -> str:
    url = f"https://wttr.in/{location}?format=j1" # uses 'wttr.in' JSON format (no API key needed)
    try:
        res = requests.get(url, timeout=10).json()
        current = res["current_condition"][0]
        today = res["weather"][0]

        desc = current["weatherDesc"][0]["value"]
        temp_f = current["temp_F"]
        high_f = today["maxtempF"]
        low_f = today["mintempF"]

        return f"{desc} | Currently {temp_f}°F (High: {high_f}°F / Low: {low_f}°F)"
    except Exception as e:
        return f"Could not fetch weather: {e}"


def get_headlines(feed_url: str, limit: int = 5) -> str:
    feed = feedparser.parse(feed_url)
    items = []
    for entry in feed.entries[:limit]:
        items.append(f"• {entry.title}\n  {entry.link}")
    return "\n".join(items)


def send_email(
    smtp_user: str,
    app_password: str,
    to_email: str,
    subject: str,
    body: str,
) -> None:
    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, app_password)
        server.send_message(msg)


def main() -> None:
    date_string = datetime.now().strftime("%A, %B %d, %Y") # Wednesday, December 23 2026
    headlines = get_headlines(NPR_FEED, limit=5)

    #testing
    payload = (
        f"{date_string}\n"
        f"Weather ({display_location}): {weather}\n\n"
        f"Headlines:\n{headlines}"
    )
    print(payload)

    # smtp_user = os.environ["SMTP_USER"]
    # app_password = os.environ["SMTP_APP_PASSWORD"]

    # for to_email, location in RECIPIENTS:
    #     weather = get_weather(location)
    #     display_location = location.replace("+", " ")

    #     payload = (
    #         f"{date_string}\n"
    #         f"Weather ({display_location}): {weather}\n\n"
    #         f"Headlines:\n{headlines}"
    #     )

    #     email_subject = f"Daily Brief ({display_location}) — {date_string}"
    #     send_email(smtp_user, app_password, to_email, email_subject, payload)

if __name__ == "__main__":
    main()
