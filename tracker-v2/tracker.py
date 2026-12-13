#!/usr/bin/env python3
"""
Tracker - a local, single-machine work + learning tracker for vulnerability
management. No dependencies beyond the Python standard library (3.8+).

Run:    python3 tracker.py
Open:   http://localhost:8000

All data lives in tracker.db (SQLite) next to this file. Back that file up and
you've backed up everything. Stopping the app or rebooting never loses data.

Optional: set TRACKER_PORT, TRACKER_HOST, or TRACKER_BACKUP2 (a second backup
folder, e.g. an external drive or synced cloud folder).
"""

import os
import time
import threading

import db
import bau
import attachments
import reporting
from server import Handler, Server

PORT = int(os.environ.get("TRACKER_PORT", "8000"))
HOST = os.environ.get("TRACKER_HOST", "127.0.0.1")  # 127.0.0.1 = this machine only
HEARTBEAT_SEC = 20


def heartbeat_loop():
    """Keep a liveness marker fresh (so a crash never over-credits a running timer)
    and take a once-a-day backup."""
    while True:
        try:
            db.set_meta("last_alive", time.time())
            reporting.maybe_daily_backup()
        except Exception:
            pass
        time.sleep(HEARTBEAT_SEC)


def main():
    db.init_db()
    attachments.migrate_links()
    bau.seed_template()
    db.reconcile_timers()
    reporting.maybe_daily_backup()
    db.set_meta("last_alive", time.time())
    threading.Thread(target=heartbeat_loop, daemon=True).start()

    with Server((HOST, PORT), Handler) as httpd:
        url = f"http://{'localhost' if HOST == '127.0.0.1' else HOST}:{PORT}"
        print(f"\n  Tracker running at  {url}")
        print(f"  Data file:          {db.DB_PATH}")
        print(f"  Backups:            {reporting.BACKUP_DIR}"
              + (f"  +  {reporting.BACKUP_DIR2}" if reporting.BACKUP_DIR2
                 else "   (set TRACKER_BACKUP2 for a 2nd copy)"))
        print("  Stop with Ctrl+C\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            db.set_meta("last_alive", time.time())
            print("\n  Stopped. Data saved.")


if __name__ == "__main__":
    main()