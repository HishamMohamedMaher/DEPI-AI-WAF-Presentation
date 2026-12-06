"""Utility script to reset and clear the WAF events and alerts database.
Used before live presentations to start with a fresh, clean dashboard.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "waf.db"

def reset_db():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    try:
        with conn:
            conn.execute("DELETE FROM waf_events;")
            conn.execute("DELETE FROM alerts;")
            conn.execute("DELETE FROM blacklist;")
        conn.close()
        
        # Vacuum separately
        conn_vac = sqlite3.connect(DB_PATH, isolation_level=None)
        conn_vac.execute("VACUUM;")
        conn_vac.close()
        
        print(" Successfully cleared all WAF events, alerts, and blacklist entries!")
        print(" Dashboard is now completely clean (0 events) and ready for your live presentation.")
    except Exception as e:
        print(f" Error resetting database: {e}")

if __name__ == "__main__":
    reset_db()
