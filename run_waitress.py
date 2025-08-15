"""
Run Flask app in production with Waitress
=========================================

Usage:
    python run_waitress.py

This script imports your Flask app from `app.py` (or another module)
and runs it under Waitress on host 0.0.0.0, port 8080.
"""

from waitress import serve

# Import your Flask app here
# Change 'app' to your actual filename (without .py)
# and 'app' to the variable name of the Flask instance
from app import app  # <-- change 'app' (first) to your file name if different

if __name__ == "__main__":
    serve(app, host="0.0.0.0", port=5000)
