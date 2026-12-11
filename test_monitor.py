#!/usr/bin/env python3
"""
Test script for SEBI monitor - runs without sending SMS
"""

import os
import sys

# Add dry-run mode by setting env var
os.environ['DRY_RUN'] = '1'

# Import and run the monitor
from sebi_monitor import check_sebi_notifications

if __name__ == '__main__':
    print("=" * 60)
    print("SEBI Grade A Monitor - TEST RUN (No SMS will be sent)")
    print("=" * 60)
    check_sebi_notifications()
    print("=" * 60)
    print("Test complete. Check output above for any detected notifications.")
    print("If this looks good, set up the scheduled run per SETUP.md")
    print("=" * 60)