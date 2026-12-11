# SEBI Grade A Notification Monitor - Setup Guide

## Overview
This monitor checks SEBI's official website every 3 hours for Grade A 2026-2027 recruitment notifications and sends SMS alerts to +919311660083.

## Prerequisites
- Python 3.8+
- Twilio account (for SMS)

## Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Twilio (for SMS)
1. Sign up at [Twilio Console](https://console.twilio.com/)
2. Get your **Account SID** and **Auth Token** from the dashboard
3. Buy a phone number (or use trial number) - this will be your `TWILIO_FROM_NUMBER`
4. Verify your destination number (+919311660083) in Twilio console (required for trial accounts)

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your Twilio credentials
```

### 4. Test Run
```bash
python sebi_monitor.py
```

## Automated Scheduling (Every 3 Hours)

### Option A: Windows Task Scheduler (Recommended)
1. Open Task Scheduler
2. Create Basic Task → "SEBI Grade A Monitor"
3. Trigger: Daily, repeat every 3 hours
4. Action: Start a program
   - Program: `python.exe` (full path, e.g., `C:\Python311\python.exe`)
   - Arguments: `C:\path\to\sebi_monitor.py`
   - Start in: `C:\path\to\`

### Option B: Cron (Linux/Mac/WSL)
```bash
# Edit crontab
crontab -e

# Add this line (runs every 3 hours at minute 0)
0 */3 * * * /usr/bin/python3 /path/to/sebi_monitor.py >> /path/to/sebi_monitor.log 2>&1
```

### Option C: GitHub Actions (Free Cloud)
See `.github/workflows/sebi-monitor.yml` for a free cloud option.

## How It Works
1. Fetches SEBI's [Opportunities page](https://www.sebi.gov.in/department/human-resources-department-37/opportunity.html) and [Vacancies page](https://www.sebi.gov.in/sebiweb/about/AboutAction.do?doVacancies=yes)
2. Parses all links looking for Grade A related keywords
3. Tracks seen notifications in `sebi_monitor_state.json` to avoid duplicates
4. Sends SMS via Twilio when new Grade A notification detected

## Keywords Monitored
- "grade a", "grade-a", "officer grade"
- "assistant manager", "sebi grade a"
- "recruitment of officers in grade a"
- Years: 2025, 2026, 2027

## Files Created
- `sebi_monitor.py` - Main monitoring script
- `requirements.txt` - Python dependencies
- `.env` - Your Twilio credentials (create from .env.example)
- `sebi_monitor_state.json` - Auto-created, tracks seen notifications
- `sebi_monitor.log` - Log file (if using cron redirect)

## Troubleshooting
- **No SMS received**: Check Twilio console for delivery status, verify phone number format
- **Script errors**: Check `sebi_monitor.log` or run manually to see output
- **False positives**: The script may catch non-Grade-A links with matching keywords - this is intentional to avoid missing the notification

## Cost
- Twilio: ~$1/month for phone number + ~$0.0075/SMS (US) or ~$0.03/SMS (India)
- Trial account: Free but requires verified numbers