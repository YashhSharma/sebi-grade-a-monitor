# SEBI Grade A 2026-2027 Notification Monitor

Automated monitoring system that checks SEBI's official website every 3 hours for Grade A officer recruitment notifications and sends SMS alerts to **+91 93116 60083**.

## 🚀 Quick Start

### 1. Get Twilio Credentials (Required for SMS)
1. Sign up at [Twilio Console](https://console.twilio.com/)
2. Get **Account SID** and **Auth Token** from Dashboard
3. Buy/verify a phone number (will be your sender number)
4. Verify **+919311660083** in Twilio (required for trial accounts)

### 2. Configure
```bash
# Copy example and edit with your credentials
cp .env.example .env
# Edit .env with your Twilio details
```

### 3. Test Run
```bash
python sebi_monitor.py
```

### 4. Set Up Automatic Checks (Every 3 Hours)

**Windows (Task Scheduler):**
1. Open Task Scheduler → Create Basic Task
2. Name: "SEBI Grade A Monitor"
3. Trigger: Daily → Repeat every 3 hours
4. Action: Start Program
   - Program: `C:\path\to\run_sebi_monitor.bat`
   - Start in: `C:\path\to\`

**GitHub Actions (Free Cloud):**
1. Push this folder to a GitHub repo
2. Add secrets in GitHub: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, `TO_PHONE_NUMBER`
3. Workflow runs automatically every 3 hours

## 📁 Files

| File | Purpose |
|------|---------|
| `sebi_monitor.py` | Main monitoring script |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for credentials |
| `.env` | **Your credentials** (create from example) |
| `run_sebi_monitor.bat` | Windows batch runner for Task Scheduler |
| `SETUP.md` | Detailed setup guide |
| `.github/workflows/sebi-monitor.yml` | GitHub Actions workflow |
| `sebi_monitor_state.json` | Auto-generated, tracks seen notifications |

## 🔍 What It Monitors

- **Primary URL**: https://www.sebi.gov.in/department/human-resources-department-37/opportunity.html
- **Secondary URL**: https://www.sebi.gov.in/sebiweb/about/AboutAction.do?doVacancies=yes

**Keywords watched:**
- "grade a", "grade-a", "officer grade"
- "assistant manager", "sebi grade a"
- "recruitment of officers in grade a"
- Years: 2025, 2026, 2027

## 💰 Cost Estimate

- **Twilio phone number**: ~$1/month
- **SMS to India**: ~$0.03/SMS
- **Expected SMS**: 1-2 per month (when notification releases)
- **Total**: ~$1-2/month

## ⚠️ Important Notes

1. **No notification released yet** - As of Dec 2026, SEBI Grade A 2026-2027 notification has not been announced
2. **Historical pattern** - Notifications typically released Jun-Oct (2024: June, 2025: October)
3. **False positives possible** - Script may catch related links; check SMS before acting
4. **State persistence** - Tracks seen URLs to avoid duplicate alerts

## 🛠 Troubleshooting

| Issue | Solution |
|-------|----------|
| No SMS | Check Twilio console → Verify numbers → Check trial limitations |
| Script fails | Run manually: `python sebi_monitor.py` to see error |
| Too many alerts | Adjust keywords in `sebi_monitor.py` |
| Want different schedule | Edit cron in `.github/workflows/sebi-monitor.yml` or Task Scheduler |

## 📄 License

MIT - Free to use and modify.