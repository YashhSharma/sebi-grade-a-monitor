@echo off
REM Install SEBI Grade A Monitor as Windows Scheduled Task
REM Run as Administrator

echo ==========================================
echo SEBI Grade A Monitor - Windows Task Installer
echo ==========================================
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Please run this script as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
echo Installing from: %SCRIPT_DIR%

REM Check if required files exist
if not exist "%SCRIPT_DIR%run_sebi_monitor.bat" (
    echo ERROR: run_sebi_monitor.bat not found in %SCRIPT_DIR%
    pause
    exit /b 1
)

if not exist "%SCRIPT_DIR%SEBI_Monitor_Task.xml" (
    echo ERROR: SEBI_Monitor_Task.xml not found in %SCRIPT_DIR%
    pause
    exit /b 1
)

REM Import the task
echo.
echo Creating scheduled task...
schtasks /create /xml "%SCRIPT_DIR%SEBI_Monitor_Task.xml" /tn "SEBI Grade A Monitor"

if %errorLevel% equ 0 (
    echo.
    echo ==========================================
    echo ✅ SUCCESS: Task installed successfully!
    echo ==========================================
    echo.
    echo The monitor will now run every 3 hours automatically.
    echo.
    echo To verify: Open Task Scheduler and look for "SEBI Grade A Monitor"
    echo To run manually: schtasks /run /tn "SEBI Grade A Monitor"
    echo To disable: schtasks /change /tn "SEBI Grade A Monitor" /disable
    echo To remove: schtasks /delete /tn "SEBI Grade A Monitor" /f
    echo.
) else (
    echo.
    echo ==========================================
    echo ❌ FAILED: Could not create task
    echo ==========================================
    echo Check if task already exists or if you have permissions.
)

pause