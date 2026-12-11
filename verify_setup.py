#!/usr/bin/env python3
"""
Verify SEBI monitor setup - checks dependencies and configuration
"""

import os
import sys
import subprocess

def check_python_version():
    """Check Python version is 3.8+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need 3.8+")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = ['requests', 'bs4', 'twilio']
    missing = []

    for pkg in required:
        try:
            __import__(pkg)
            print(f"✅ {pkg} - installed")
        except ImportError:
            print(f"❌ {pkg} - NOT installed")
            missing.append(pkg)

    if missing:
        print(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True

def check_env_file():
    """Check if .env file exists and has required variables"""
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("   Copy .env.example to .env and fill in your credentials")
        return False

    print("✅ .env file exists")

    # Check for required variables
    required_vars = ['TWILIO_ACCOUNT_SID', 'TWILIO_AUTH_TOKEN', 'TWILIO_FROM_NUMBER']
    missing_vars = []

    with open('.env', 'r') as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=" not in content or f"{var}=your_" in content:
                missing_vars.append(var)

    if missing_vars:
        print(f"⚠️  Missing/placeholder values in .env: {', '.join(missing_vars)}")
        return False

    print("✅ All Twilio credentials configured")
    return True

def check_state_file():
    """Check if state file exists (ok if not - will be created)"""
    if os.path.exists('sebi_monitor_state.json'):
        print("✅ State file exists")
    else:
        print("ℹ️  State file will be created on first run")
    return True

def main():
    print("=" * 60)
    print("SEBI Grade A Monitor - Setup Verification")
    print("=" * 60)

    all_ok = True
    all_ok &= check_python_version()
    print()
    all_ok &= check_dependencies()
    print()
    all_ok &= check_env_file()
    print()
    all_ok &= check_state_file()
    print()

    print("=" * 60)
    if all_ok:
        print("✅ All checks passed! Ready to run.")
        print("\nTest run (no SMS):")
        print("  python test_monitor.py")
        print("\nActual run (sends SMS):")
        print("  python sebi_monitor.py")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
    print("=" * 60)

    return 0 if all_ok else 1

if __name__ == '__main__':
    sys.exit(main())