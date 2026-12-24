import os
import html
import smtplib
from email.message import EmailMessage
from datetime import datetime
import requests
import feedparser

# variables
RECIPIENTS = [
    ("grantbyxbe@yahoo.com", "Grant", "Cincinnati"), # may be written as 'New+York'
    #("vbyxbe0208@gmail.com", "Vanessa", "Cincinnati")
]
NPR_WORLD_HEADLINES    = "https://feeds.npr.org/1004/rss.xml" # 1004 is world
NPR_NATIONAL_HEADLINES = "https://feeds.npr.org/1003/rss.xml" # 1003 is national
NPR_SPORTS             = "https://feeds.npr.org/1055/rss.xml" # 1055 is sports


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

        return f"{weather_description} | Currently {temp_f}°F (High {high_f}°F / Low {low_f}°F)"
    except Exception as e:
        return f"Could not fetch weather data: {e}"


def get_traffic(location: str) -> str:
    car_url = f"https://news.google.com/rss/search?q={location}+highway+traffic+accidents&hl=en-US&gl=US&ceid=US:en"
    transit_url = f"https://news.google.com/rss/search?q={location}+train+OR+rail+OR+transit+delays&hl=en-US&gl=US&ceid=US:en"

    car_html = get_site_data(car_url, limit=3)
    transit_html = get_site_data(transit_url, limit=3)

    return f"<h4>Roads &amp; Traffic</h4>\n{car_html}\n<h4>Train &amp; Transit</h4>\n{transit_html}"


def get_site_data(feed_url: str, limit: int = 3) -> str:
    feed = feedparser.parse(feed_url)
    items = []

    for entry in feed.entries[:limit]:
        title = html.escape(entry.title)
        link = html.escape(entry.link, quote=True)
        items.append(f'<li>{title} &rarr; <a href="{link}">Link</a></li>')

    return f"<ul>\n{''.join(items)}\n</ul>"


def get_local_news_url(location: str) -> str:
    return f"https://news.google.com/rss/search?q={location}+local+news&hl=en-US&gl=US&ceid=US:en"


def send_email(
    smtp_user: str,
    smtp_app_password: str,
    email: str,
    subject: str,
    html_body: str,
) -> None:
    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = email
    msg["Subject"] = subject
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, smtp_app_password)
        server.send_message(msg)


def main() -> None:
    date_string = datetime.now().strftime("%A, %B %d %Y") # Wednesday, December 23 2026
    world_headlines = get_site_data(NPR_WORLD_HEADLINES, limit=3)
    national_headlines = get_site_data(NPR_NATIONAL_HEADLINES, limit=3)
    sports = get_site_data(NPR_SPORTS, limit=3)

    smtp_user = os.environ["SMTP_USER"]
    smtp_app_password = os.environ["SMTP_APP_PASSWORD"]

    for email, name, location in RECIPIENTS:
        display_location = location.replace("+", " ")
        weather = get_weather(location)
        traffic = get_traffic(location)
        local_url = get_local_news_url(location)
        local_headlines = get_site_data(local_url, limit=3)

        payload = f"""\
<html>
    <body style="font-family: Arial, sans-serif; line-height: 1.5; color: #222;">
        <h2>{html.escape(name)}'s Daily Brief</h2>
        <p>{html.escape(date_string)}</p>

        <h3>{html.escape(display_location)} Weather</h3>
        <p>{html.escape(weather)}</p>

        <h3>Local Traffic</h3>
        {traffic}

        <h3>World Headlines</h3>
        {world_headlines}

        <h3>National Headlines</h3>
        {national_headlines}

        <h3>Local Headlines</h3>
        {local_headlines}

        <h3>Sports</h3>
        {sports}

        <h4>Interested in contributing?</h4>
        <p><a href="https://github.com/grantbyx/daily-brief">About</a></p>
    </body>
</html>
"""

        email_subject = f"Daily Brief - {date_string}"
        send_email(smtp_user, smtp_app_password, email, email_subject, payload)


if __name__ == "__main__":
    main()
