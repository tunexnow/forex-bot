import requests
from datetime import datetime, timedelta

def check_red_news(symbol):
    try:
        # Replace with your own calendar API if needed
        url = "https://nfs.faireconomy.media/ff_calendar_this_week.json"
        response = requests.get(url)
        news_data = response.json()

        now = datetime.utcnow()
        for news in news_data:
            if news["impact"] == "High":
                news_time = datetime.strptime(news["date"] + " " + news["time"], "%b %d, %Y %H:%M")
                delta = abs((news_time - now).total_seconds())
                if delta < 1800:  # 30 minutes window
                    return True
        return False
    except:
        return False
