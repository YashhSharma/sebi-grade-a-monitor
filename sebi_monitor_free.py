#!/usr/bin/env python3
"""
SEBI Grade A 2026-2027 Notification Monitor - FREE VERSION v2 (fixed)
- No emoji in HTTP headers (caused latin-1 error)
- Only alerts for 2026/2027 OR a new careerId higher than baseline
- Sends via ntfy.sh JSON API (unicode-safe)
"""
import os, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup

NTFY_TOPIC = os.environ.get('NTFY_TOPIC')

SEBI_OPPORTUNITIES_URL = 'https://www.sebi.gov.in/department/human-resources-department-37/opportunity.html'
SEBI_VACANCIES_URL = 'https://www.sebi.gov.in/sebiweb/about/AboutAction.do?doVacancies=yes'

GRADE_A_KEYWORDS = [
    'grade a', 'grade-a', 'officer grade', 'assistant manager',
    'sebi grade a', 'recruitment of officers in grade a',
    'recruitment of officer grade a',
]
TARGET_YEARS = ['2026', '2027']  # <-- only these years alert on first run

STATE_FILE = os.path.join(os.path.dirname(__file__), 'sebi_monitor_state.json')

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'seen_links': [], 'last_check': None, 'max_career_id': 0, 'initialized': False}

def save_state(state):
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)

def fetch_page(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    try:
        r = requests.get(url, headers=headers, timeout=30)
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def parse_opportunities(html):
    soup = BeautifulSoup(html, 'html.parser')
    notifications = []
    for link in soup.find_all('a', href=True):
        text = link.get_text(strip=True)
        text_low = text.lower()
        href = link['href']
        if href.startswith('/'):
            href = 'https://www.sebi.gov.in' + href
        elif not href.startswith('http'):
            continue
        is_grade_a = any(k in text_low for k in GRADE_A_KEYWORDS)
        has_target_year = any(y in text for y in TARGET_YEARS)
        m = re.search(r'careerId=(\d+)', href)
        career_id = int(m.group(1)) if m else 0
        if is_grade_a:
            notifications.append({
                'title': text, 'url': href,
                'is_grade_a': is_grade_a,
                'has_target_year': has_target_year,
                'career_id': career_id,
            })
    return notifications

def send_ntfy_notification(title, message, url):
    """Send via ntfy JSON API - unicode safe, no header encoding issues."""
    if not NTFY_TOPIC:
        print("NTFY_TOPIC not configured. Skipping push notification.")
        print(f"Would send: {title} - {message}")
        return False
    try:
        payload = {
            "topic": NTFY_TOPIC,
            "title": title,
            "message": message,
            "priority": 5,          # 5 = max (urgent)
            "tags": ["bell", "warning"],
            "actions": [{"action": "view", "label": "View Notification", "url": url, "clear": True}],
        }
        r = requests.post("https://ntfy.sh/", json=payload, timeout=15)
        r.raise_for_status()
        print("Push notification sent via ntfy.sh!")
        return True
    except Exception as e:
        print(f"Error sending ntfy notification: {e}")
        return False

def check_sebi_notifications():
    print(f"[{datetime.now()}] Checking SEBI notifications...")
    state = load_state()
    seen_links = set(state.get('seen_links', []))
    prev_max = int(state.get('max_career_id', 0) or 0)
    initialized = bool(state.get('initialized', False))
    print(f"Baseline initialized={initialized}, previous max careerId={prev_max}, seen={len(seen_links)}")

    new_notifications = []
    current_max = prev_max

    for url in [SEBI_OPPORTUNITIES_URL, SEBI_VACANCIES_URL]:
        html = fetch_page(url)
        if not html:
            continue
        for notif in parse_opportunities(html):
            current_max = max(current_max, notif['career_id'])
            if notif['url'] in seen_links:
                continue
            seen_links.add(notif['url'])
            # ALERT RULE:
            #  - title contains 2026/2027, OR
            #  - after baseline exists, careerId is higher than any previously seen
            is_brand_new = initialized and notif['career_id'] > prev_max and notif['career_id'] > 0
            if notif['has_target_year'] or is_brand_new:
                new_notifications.append(notif)

    if new_notifications:
        print(f"Found {len(new_notifications)} NEW target notification(s)!")
        # One combined push to avoid spam
        lines = "\n\n".join(f"{n['title']}\n{n['url']}" for n in new_notifications[:5])
        if len(new_notifications) > 5:
            lines += f"\n\n...and {len(new_notifications)-5} more. Check SEBI site."
        send_ntfy_notification(
            "SEBI Grade A 2026-2027 Alert!",
            lines,
            new_notifications[0]['url']
        )
        for n in new_notifications:
            print(f"  - {n['title']} | careerId={n['career_id']} | targetYear={n['has_target_year']}")
    else:
        print("No new 2026/2027 notifications found. (Old 2015-2025 links ignored)")

    state['seen_links'] = list(seen_links)
    state['last_check'] = datetime.now().isoformat()
    state['max_career_id'] = current_max
    state['initialized'] = True
    save_state(state)
    print(f"State saved. max careerId now={current_max}, total seen={len(seen_links)}")
    return new_notifications

if __name__ == '__main__':
    check_sebi_notifications()
