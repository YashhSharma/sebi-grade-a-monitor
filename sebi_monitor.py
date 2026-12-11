#!/usr/bin/env python3
"""
SEBI Grade A 2026-2027 Notification Monitor
Checks SEBI's opportunities page every 3 hours for new Grade A notifications.
Sends SMS via Twilio when detected.
"""

import os
import re
import json
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from twilio.rest import Client

# Configuration - Set these as environment variables
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_FROM_NUMBER = os.environ.get('TWILIO_FROM_NUMBER')  # Your Twilio phone number
TO_PHONE_NUMBER = '+919311660083'  # Your phone number

# Dry run mode (for testing without sending SMS)
DRY_RUN = os.environ.get('DRY_RUN', '').lower() in ('1', 'true', 'yes')

# SEBI URLs
SEBI_OPPORTUNITIES_URL = 'https://www.sebi.gov.in/department/human-resources-department-37/opportunity.html'
SEBI_VACANCIES_URL = 'https://www.sebi.gov.in/sebiweb/about/AboutAction.do?doVacancies=yes'

# Keywords to detect Grade A notification
GRADE_A_KEYWORDS = [
    'grade a',
    'grade-a',
    'officer grade',
    'assistant manager',
    'sebi grade a',
    'securities and exchange board of india grade a',
    'recruitment of officers in grade a',
]

# State file to track seen notifications
STATE_FILE = os.path.join(os.path.dirname(__file__), 'sebi_monitor_state.json')


def load_state():
    """Load the previous state of seen notifications."""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {'seen_links': [], 'last_check': None}


def save_state(state):
    """Save the current state."""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)


def fetch_page(url):
    """Fetch a web page with proper headers."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def parse_opportunities(html):
    """Parse SEBI opportunities page for notification links."""
    soup = BeautifulSoup(html, 'html.parser')
    notifications = []

    # SEBI's opportunities page typically has links in tables or lists
    # Look for all links that might be notifications
    for link in soup.find_all('a', href=True):
        text = link.get_text(strip=True).lower()
        href = link['href']

        # Make relative URLs absolute
        if href.startswith('/'):
            href = 'https://www.sebi.gov.in' + href
        elif not href.startswith('http'):
            continue

        # Check if this looks like a Grade A notification
        is_grade_a = any(keyword in text for keyword in GRADE_A_KEYWORDS)

        # Also check for year patterns (2026, 2027)
        has_recent_year = any(year in text for year in ['2026', '2027', '2025'])

        if is_grade_a or has_recent_year:
            notifications.append({
                'title': link.get_text(strip=True),
                'url': href,
                'is_grade_a': is_grade_a,
                'has_recent_year': has_recent_year,
            })

    return notifications


def is_new_notification(notification, seen_links):
    """Check if this notification is new (not seen before)."""
    return notification['url'] not in seen_links


def send_sms(message):
    """Send SMS via Twilio."""
    if DRY_RUN:
        print(f"[DRY RUN] Would send SMS: {message}")
        return True

    if not all([TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER]):
        print("Twilio credentials not configured. Skipping SMS.")
        print(f"Would send: {message}")
        return False

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=message,
            from_=TWILIO_FROM_NUMBER,
            to=TO_PHONE_NUMBER
        )
        print(f"SMS sent successfully! SID: {message.sid}")
        return True
    except Exception as e:
        print(f"Error sending SMS: {e}")
        return False


def check_sebi_notifications():
    """Main function to check for SEBI Grade A notifications."""
    print(f"[{datetime.now()}] Checking SEBI notifications...")

    state = load_state()
    seen_links = set(state.get('seen_links', []))

    new_notifications = []

    # Check main opportunities page
    for url in [SEBI_OPPORTUNITIES_URL, SEBI_VACANCIES_URL]:
        html = fetch_page(url)
        if html:
            notifications = parse_opportunities(html)
            for notif in notifications:
                if is_new_notification(notif, seen_links):
                    new_notifications.append(notif)
                    seen_links.add(notif['url'])

    if new_notifications:
        print(f"Found {len(new_notifications)} new notification(s)!")

        for notif in new_notifications:
            # Send SMS for each new notification
            msg = f"🚨 SEBI Grade A Alert!\n\n{notif['title']}\n{notif['url']}\n\nCheck now!"
            send_sms(msg)

            # Also print to console/log
            print(f"  - {notif['title']}")
            print(f"    URL: {notif['url']}")
            print(f"    Grade A match: {notif['is_grade_a']}")
            print(f"    Recent year: {notif['has_recent_year']}")
    else:
        print("No new notifications found.")

    # Update state
    state['seen_links'] = list(seen_links)
    state['last_check'] = datetime.now().isoformat()
    save_state(state)

    return new_notifications


if __name__ == '__main__':
    check_sebi_notifications()