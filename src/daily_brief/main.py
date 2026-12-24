import os
import smtplib
from email.message import EmailMessage
from datetime import datetime
import requests
import feedparser

# variables
RECIPIENTS = [
    ("grantbyxbe@yahoo.com", "Grant", "Cincinnati"),
    ("grantbyxbe@yahoo.com", "Grant2", "New+York")
]
NPR_HEADLINES = "https://feeds.npr.org/1004/rss.xml" # 1004 is world news
NPR_SPORTS = "https://feeds.npr.org/1055/rss.xml"    # 1055 is sports


def get_weather(location: str) -> str:
    url = f"https://wttr.in/{location}?format=j1" # uses 'wttr.in' JSON format (no API key needed)

    try:
        site_date = requests.get(url, timeout=10).json()
        current_condition = site_date["current_condition"][0]
        today = site_date["weather"][0]

        weather_description = current_condition["weatherDesc"][0]["value"]
        temp_f = current_condition["temp_F"]
        high_f = today["maxtempF"]
        low_f = today["mintempF"]

        return f"{weather_description} | Currently {temp_f}°F (High: {high_f}°F / Low: {low_f}°F)"
    except Exception as e:
        return f"Could not fetch weather data: {e}"


def get_site_data(feed_url: str, limit: int = 5) -> str:
    feed = feedparser.parse(feed_url)
    items = []
    for entry in feed.entries[:limit]:
        items.append(f"• {entry.title} -> [Link]({entry.link})")
    return "\n".join(items)


def send_email(
    smtp_user: str,
    app_password: str,
    email: str,
    subject: str,
    body: str,
) -> None:
    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, app_password)
        server.send_message(msg)


def main() -> None:
    date_string = datetime.now().strftime("%A, %B %d, %Y") # Wednesday, December 23 2026
    headlines = get_site_data(NPR_HEADLINES, limit=5)
    sports = get_site_data(NPR_SPORTS, limit=5)

    #smtp_user = os.environ["SMTP_USER"]
    #app_password = os.environ["SMTP_APP_PASSWORD"]

    for email, name, location in RECIPIENTS:
        weather = get_weather(location)
        display_location = location.replace("+", " ")

        payload = (
            f"{name}'s Daily Brief\n"
            f"{date_string}\n\n"
            f"{display_location} Weather:\n{weather}\n"
            f"Headlines:\n{headlines}\n"
            f"Sports:\n{sports}\n"
        )
        print(payload)

        #email_subject = f"Daily Brief ({display_location}) — {date_string}"
        #send_email(smtp_user, app_password, email, email_subject, payload)

if __name__ == "__main__":
    main()
