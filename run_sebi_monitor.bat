@echo off
REM SEBI Grade A Monitor - Windows Batch Runner
REM Run this via Task Scheduler every 3 hours

cd /d "%~dp0"

echo [%date% %time%] Starting SEBI Grade A monitor...

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and fill in your Twilio credentials
    pause
    exit /b 1
)

REM Run the monitor
python sebi_monitor.py

echo [%date% %time%] Monitor completed.