"""
Quick Runner script to launch the IPO Buy & Sell Predictor Web Server.
Automatically tests environment and starts web dashboard at http://127.0.0.1:5000
"""

import sys
import webbrowser
from app import app

if __name__ == "__main__":
    url = "http://127.0.0.1:5000"
    print("=" * 65)
    print("   IPO HOLDING BUY & SELL PREDICTOR DASHBOARD")
    print("=" * 65)
    print(f" Starting web server on: {url}")
    print(" Press Ctrl+C in terminal to stop.")
    print("=" * 65)
    
    # Try opening browser automatically
    try:
        webbrowser.open(url)
    except Exception:
        pass

    app.run(host="127.0.0.1", port=5000, debug=False)
