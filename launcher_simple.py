#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple launcher for Soroban app - localhost only
"""

import os
import sys
import webbrowser
import time
import threading

def check_dependencies():
    """Check for required dependencies."""
    print("Checking dependencies...")
    
    try:
        import flask
        print("  [OK] Flask")
        return True
    except ImportError:
        print("  [ERROR] Flask not found")
        print("Install with: pip install flask")
        return False

def launch_app():
    """Launch the application."""
    print("\nStarting Soroban Training Application...")
    print("=" * 50)
    print("URL: http://localhost:5000")
    print("Browser will open automatically in 3 seconds")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    # Open browser
    def open_browser():
        time.sleep(3)
        try:
            webbrowser.open("http://localhost:5000")
            print("Browser opened")
        except:
            print("Could not open browser automatically")
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Launch app
    try:
        from app import app
        app.run(host='localhost', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n\nApplication stopped by user")
    except Exception as e:
        print(f"\nError: {e}")

def main():
    """Main function."""
    print("\n" + "=" * 50)
    print("SOROBAN TRAINING APP - LAUNCHER")
    print("=" * 50)
    
    if not check_dependencies():
        return 1
    
    launch_app()
    return 0

if __name__ == "__main__":
    sys.exit(main())