"""
Database layer for the work tracker.

Owns the SQLite connection, the schema, and safe migrations. Migrations only ADD
columns / tables, they never drop or recreate, so an existing tracker.db keeps all
its data. Also holds tiny shared helpers used across every other module.
"""

import os
import time
import json
import sqlite3
import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracker.db")
ATTACH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attachments")

# Work-type is a first-class label on every work item. Learning is a *domain*,
# not a work-type, because it needs its own study-hours tracking.
WORK_TYPES = ["bau", "automation", "initiative", "extra"]
WORK_TYPE_LABELS = {
    "bau": "BAU",
    "automation": "Automation",
    "initiative": "Initiative",
    "extra": "Out-of-scope",
}

DOMAINS = ["work", "learning", "people"]


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def _cols(conn, table):
    return [r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]


def _add_col(conn, table, col, decl):
    if col not in _cols(conn, table):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT NOT NULL,
            work_type TEXT DEFAULT '',
            title TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'inbox',
            priority TEXT DEFAULT '',
            requester TEXT DEFAULT '',
            source TEXT DEFAULT '',
            due TEXT DEFAULT '',
            topic TEXT DEFAULT '',
            subtopic TEXT DEFAULT '',
            takeaway TEXT DEFAULT '',
            shareable INTEGER DEFAULT 0,
            notes TEXT DEFAULT '',
            labels TEXT DEFAULT '',
            plan_date TEXT DEFAULT '',
            est_minutes INTEGER DEFAULT 0,
            seconds_spent INTEGER DEFAULT 0,
            timer_running INTEGER DEFAULT 0,
            timer_started_at REAL,
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            attach_kind TEXT DEFAULT '',
            attach_value TEXT DEFAULT '',
            attach_label TEXT DEFAULT '',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            label TEXT DEFAULT '',
            kind TEXT NOT NULL DEFAULT 'url',
            value TEXT NOT NULL DEFAULT '',
            note TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    conn.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")

    # Standalone reference library (not attached to any task).
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT DEFAULT '',
            kind TEXT NOT NULL DEFAULT 'url',
            value TEXT NOT NULL DEFAULT '',
            note TEXT DEFAULT '',
            labels TEXT DEFAULT '',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
    """)

    # BAU / recurring task *definitions*. These are not board items; each one is a
    # repetitive task that gets ticked once per period in the bau_periods table.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recurrences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT NOT NULL DEFAULT 'work',
            bau_group TEXT DEFAULT '',
            title TEXT NOT NULL DEFAULT '',
            labels TEXT DEFAULT '',
            priority TEXT DEFAULT '',
            requester TEXT DEFAULT '',
            source TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            freq TEXT NOT NULL DEFAULT 'weekly',
            weekday INTEGER DEFAULT 0,
            interval INTEGER DEFAULT 7,
            monthday INTEGER DEFAULT 1,
            last_made TEXT,
            active INTEGER DEFAULT 1,
            created_at REAL NOT NULL
        )
    """)

    # One row per (BAU task, period). Presence + done=1 means "done for that period".
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bau_periods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rec_id INTEGER NOT NULL,
            period_key TEXT NOT NULL,
            done INTEGER DEFAULT 0,
            done_at REAL,
            UNIQUE(rec_id, period_key)
        )
    """)

    # Per-BAU activity log. Each entry can carry an attachment and is tagged with
    # the period it belongs to, so history is retained forever even after ticking.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bau_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rec_id INTEGER NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            attach_kind TEXT DEFAULT '',
            attach_value TEXT DEFAULT '',
            attach_label TEXT DEFAULT '',
            period_key TEXT DEFAULT '',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
    """)

    # Persistent links / files attached to a BAU task (kept across all periods).
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bau_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rec_id INTEGER NOT NULL,
            label TEXT DEFAULT '',
            kind TEXT NOT NULL DEFAULT 'url',
            value TEXT NOT NULL DEFAULT '',
            note TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS connections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            a_id INTEGER NOT NULL,
            b_id INTEGER NOT NULL,
            label TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    # Questions you want answered: who to ask, what to ask, a check-in date that
    # keeps resurfacing until answered, and the answer itself once it arrives.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL DEFAULT '',
            topic TEXT DEFAULT '',
            ask_who TEXT DEFAULT '',
            what_to_ask TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'open',
            asked_at REAL,
            next_check TEXT DEFAULT '',
            check_count INTEGER DEFAULT 0,
            last_checked REAL,
            answer TEXT DEFAULT '',
            answered_by TEXT DEFAULT '',
            answered_at REAL,
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
    """)

    # Every time a planned item is pushed to another day, with the reason why.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS slips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            from_date TEXT DEFAULT '',
            to_date TEXT DEFAULT '',
            reason TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    # Directed links between blocks of a chain: "this step unblocks / feeds that one".
    conn.execute("""
        CREATE TABLE IF NOT EXISTS block_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_id INTEGER NOT NULL,
            to_id INTEGER NOT NULL,
            label TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    # Distribution lists live in People (work_type 'dl'); this says which people are on which.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS dl_members (
            dl_id INTEGER NOT NULL,
            person_id INTEGER NOT NULL,
            PRIMARY KEY (dl_id, person_id)
        )
    """)

    # The managed list of workstreams (areas you own end to end). Items store the name;
    # this table is what the pickers offer, and what a rename updates everywhere.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS workstreams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
            created_at REAL NOT NULL
        )
    """)

    # Files, folders, links and pasted screenshots attached to a task / chain step / project.
    # Uploads live on disk under ATTACH_DIR (`stored`); paths and links are only recorded.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS attachments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            kind TEXT NOT NULL DEFAULT 'url',
            name TEXT DEFAULT '',
            value TEXT DEFAULT '',
            stored TEXT DEFAULT '',
            mime TEXT DEFAULT '',
            size INTEGER DEFAULT 0,
            is_dir INTEGER DEFAULT 0,
            summary TEXT DEFAULT '',
            created_at REAL NOT NULL
        )
    """)

    # ---- migrations for databases created by an older version -----------------
    _add_col(conn, "items", "work_type", "TEXT DEFAULT ''")
    _add_col(conn, "items", "labels", "TEXT DEFAULT ''")
    _add_col(conn, "items", "plan_date", "TEXT DEFAULT ''")
    _add_col(conn, "items", "requester", "TEXT DEFAULT ''")
    _add_col(conn, "items", "parent_id", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "prev_id", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "prev_label", "TEXT DEFAULT ''")
    _add_col(conn, "items", "workstream", "TEXT DEFAULT ''")
    _add_col(conn, "items", "boss", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "completed_at", "REAL")
    _add_col(conn, "items", "outcome", "TEXT DEFAULT ''")
    _add_col(conn, "entries", "attach_kind", "TEXT DEFAULT ''")
    _add_col(conn, "entries", "attach_value", "TEXT DEFAULT ''")
    _add_col(conn, "entries", "attach_label", "TEXT DEFAULT ''")
    _add_col(conn, "entries", "channel", "TEXT DEFAULT ''")
    _add_col(conn, "attachments", "entry_id", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "waiting_on", "TEXT DEFAULT ''")
    _add_col(conn, "items", "chase_date", "TEXT DEFAULT ''")
    _add_col(conn, "items", "rec_id", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "dropped", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "repeat_days", "INTEGER DEFAULT 0")
    _add_col(conn, "items", "plan_time", "TEXT DEFAULT ''")
    _add_col(conn, "items", "meet_date", "TEXT DEFAULT ''")
    _add_col(conn, "block_links", "note", "TEXT DEFAULT ''")
    _add_col(conn, "attachments", "filename", "TEXT DEFAULT ''")
    conn.execute("UPDATE attachments SET filename = name WHERE filename = ''")
    _add_col(conn, "links", "note", "TEXT DEFAULT ''")
    _add_col(conn, "recurrences", "bau_group", "TEXT DEFAULT ''")
    _add_col(conn, "bau_periods", "plan_date", "TEXT DEFAULT ''")
    # seed the workstream list from whatever names are already in use (idempotent)
    conn.execute("INSERT OR IGNORE INTO workstreams (name, created_at) "
                 "SELECT DISTINCT workstream, ? FROM items WHERE workstream != ''", (time.time(),))
    conn.execute("INSERT OR IGNORE INTO workstreams (name, created_at) "
                 "SELECT DISTINCT bau_group, ? FROM recurrences WHERE bau_group != ''", (time.time(),))
    conn.commit()

    # Old 'ideas' items map cleanly onto the new model: an idea to improve the
    # company is an Initiative. Migrate once, guarded by a meta flag.
    if get_meta("ideas_migrated") != "1":
        conn.execute(
            "UPDATE items SET domain='work', work_type='initiative' "
            "WHERE domain='ideas' AND (work_type IS NULL OR work_type='')"
        )
        conn.commit()
        set_meta("ideas_migrated", "1")

    conn.close()


def get_meta(key):
    conn = get_db()
    r = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    conn.close()
    return r["value"] if r else None


def set_meta(key, value):
    conn = get_db()
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?,?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (key, str(value)),
    )
    conn.commit()
    conn.close()


def reconcile_timers():
    """On startup, stop any timer left running and credit it only up to the last
    moment the app was known to be alive (so a crash never inflates time)."""
    last = get_meta("last_alive")
    last = float(last) if last else None
    conn = get_db()
    rows = conn.execute(
        "SELECT id, timer_started_at, seconds_spent FROM items WHERE timer_running = 1"
    ).fetchall()
    for r in rows:
        started = r["timer_started_at"]
        bank = 0
        if started and last and last > started:
            bank = int(last - started)
        new_total = (r["seconds_spent"] or 0) + max(bank, 0)
        conn.execute(
            "UPDATE items SET timer_running = 0, timer_started_at = NULL, seconds_spent = ? WHERE id = ?",
            (new_total, r["id"]),
        )
    conn.commit()
    conn.close()


# ---- shared helpers used everywhere ----------------------------------------

def parse_labels(s):
    if not s:
        return []
    try:
        v = json.loads(s)
        return v if isinstance(v, list) else []
    except (json.JSONDecodeError, TypeError):
        return [x.strip() for x in str(s).split(",") if x.strip()]


def row_to_dict(r):
    d = {k: r[k] for k in r.keys()}
    if "labels" in d:
        d["labels"] = parse_labels(d["labels"])
    return d


def ts(ep):
    """Epoch seconds -> 'YYYY-MM-DD HH:MM' (blank on bad input)."""
    try:
        return datetime.datetime.fromtimestamp(ep).strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError, OSError):
        return ""