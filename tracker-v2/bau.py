"""
BAU (business-as-usual) tracking.

A BAU task is a repetitive responsibility (e.g. "Review backup coverage")
that recurs on a cadence. Unlike board items, a BAU task is never "finished" for
good, it is ticked *per period*: done-for-this-week, done-for-this-month, etc.

Definitions live in the `recurrences` table (reused from the old app, now with a
`bau_group`). Completion lives in `bau_periods`, one row per (task, period).
"""

import json
import time
import datetime

from db import get_db, get_meta, set_meta, parse_labels

FREQS = ["daily", "weekly", "monthly", "quarterly", "patch_tues"]

MON = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MON_FULL = ["", "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"]


# ---- period math ------------------------------------------------------------

def _norm_freq(freq):
    if freq in FREQS:
        return freq
    if freq == "patch_tuesday":
        return "patch_tues"
    # legacy 'every_n' and anything unknown collapse to weekly
    return "weekly"


def _quarter(d):
    return (d.month - 1) // 3 + 1


def _nth_weekday(year, month, weekday, n):
    """Date of the nth `weekday` (0=Mon) in a given month."""
    first = datetime.date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return datetime.date(year, month, 1 + offset + (n - 1) * 7)


def period_key(freq, d):
    """A stable string identifying the period that date `d` falls into."""
    freq = _norm_freq(freq)
    if freq == "daily":
        return d.isoformat()
    if freq in ("monthly", "patch_tues"):
        return f"{d.year}-{d.month:02d}"
    if freq == "quarterly":
        return f"{d.year}-Q{_quarter(d)}"
    y, w, _ = d.isocalendar()  # weekly (and fallback)
    return f"{y}-W{w:02d}"


def period_label(freq, key):
    """Human-readable label for a period key."""
    freq = _norm_freq(freq)
    try:
        if freq == "daily":
            d = datetime.date.fromisoformat(key)
            return f"{d.strftime('%a')} {d.day} {MON[d.month]}"
        if freq == "monthly":
            y, m = key.split("-")
            return f"{MON_FULL[int(m)]} {y}"
        if freq == "patch_tues":
            y, m = key.split("-")
            pt = _nth_weekday(int(y), int(m), 1, 2)  # 2nd Tuesday
            return f"Patch Tue · {MON[int(m)]} {y} (2nd Tue = {pt.day} {MON[int(m)]})"
        if freq == "quarterly":
            y, q = key.split("-")
            return f"{q} {y}"
        # weekly
        y, w = key.split("-W")
        return f"Week {int(w)} · {y}"
    except (ValueError, IndexError):
        return key


def cadence_text(freq):
    freq = _norm_freq(freq)
    return {
        "daily": "Daily",
        "weekly": "Weekly",
        "monthly": "Monthly",
        "quarterly": "Quarterly",
        "patch_tues": "Patch Tuesday (2nd Tue)",
    }.get(freq, freq)


def _prev_period_date(freq, d):
    """Step one period back from date `d` (lands inside the prior period)."""
    freq = _norm_freq(freq)
    if freq == "daily":
        return d - datetime.timedelta(days=1)
    if freq in ("monthly", "patch_tues"):
        return d.replace(day=1) - datetime.timedelta(days=1)  # last day of prev month
    if freq == "quarterly":
        first = d.replace(day=1)
        for _ in range(3):
            first = (first - datetime.timedelta(days=1)).replace(day=1)
        return first
    return d - datetime.timedelta(days=7)  # weekly + fallback


def _history_keys(freq, n):
    """Last `n` period keys ending at the current period, oldest-first."""
    today = datetime.date.today()
    keys, d = [], today
    for _ in range(n):
        keys.append(period_key(freq, d))
        d = _prev_period_date(freq, d)
    return list(reversed(keys))


# How close to a period's end (in days) counts as "ending soon" per cadence.
_SOON_THRESHOLD = {"weekly": 2, "monthly": 3, "quarterly": 10, "patch_tues": 3}


def period_bounds(freq, d):
    """(start_date, end_date) of the period that date `d` falls into."""
    freq = _norm_freq(freq)
    one = datetime.timedelta(days=1)
    if freq == "daily":
        return d, d
    if freq in ("monthly", "patch_tues"):
        start = d.replace(day=1)
        nxt = (start + datetime.timedelta(days=32)).replace(day=1)
        return start, nxt - one
    if freq == "quarterly":
        q = (d.month - 1) // 3
        start = datetime.date(d.year, q * 3 + 1, 1)
        endm = q * 3 + 3
        nxt = datetime.date(d.year + (1 if endm == 12 else 0), 1 if endm == 12 else endm + 1, 1)
        return start, nxt - one
    # weekly + fallback: Monday..Sunday
    start = d - datetime.timedelta(days=d.weekday())
    return start, start + datetime.timedelta(days=6)


def _period_meta(freq, done):
    """period_end iso, days_left, ending_soon for the CURRENT period."""
    today = datetime.date.today()
    _, end = period_bounds(freq, today)
    days_left = (end - today).days
    soon = (freq != "daily") and (not done) and (0 <= days_left <= _SOON_THRESHOLD.get(freq, 2))
    return end.isoformat(), days_left, soon


# ---- definitions ------------------------------------------------------------

def create_recurrence(data):
    labels = data.get("labels", [])
    labels = json.dumps(labels if isinstance(labels, list) else parse_labels(labels))
    conn = get_db()
    conn.execute("""
        INSERT INTO recurrences
        (domain, bau_group, title, labels, priority, requester, source, notes,
         freq, weekday, interval, monthday, last_made, active, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,NULL,1,?)
    """, (
        data.get("domain", "work"),
        (data.get("bau_group") or "").strip(),
        data.get("title", "").strip(),
        labels,
        data.get("priority", ""),
        data.get("requester", ""),
        data.get("source", ""),
        data.get("notes", ""),
        _norm_freq(data.get("freq", "weekly")),
        int(data.get("weekday", 0) or 0),
        int(data.get("interval", 7) or 7),
        int(data.get("monthday", 1) or 1),
        time.time(),
    ))
    conn.commit()
    conn.close()
    return list_bau()


def delete_recurrence(rid):
    conn = get_db()
    conn.execute("DELETE FROM recurrences WHERE id = ?", (rid,))
    conn.execute("DELETE FROM bau_periods WHERE rec_id = ?", (rid,))
    conn.commit()
    conn.close()
    return list_bau()


def _done_map(conn, rid):
    rows = conn.execute(
        "SELECT period_key, done_at FROM bau_periods WHERE rec_id = ? AND done = 1", (rid,)
    ).fetchall()
    return {r["period_key"]: r["done_at"] for r in rows}


def list_bau(history_n=7):
    """Every active BAU task with its current-period status and a short streak."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM recurrences WHERE active = 1 "
        "ORDER BY bau_group COLLATE NOCASE, created_at ASC"
    ).fetchall()
    today = datetime.date.today()
    out = []
    for r in rows:
        rid = r["id"]
        freq = _norm_freq(r["freq"])
        cur_key = period_key(freq, today)
        done_at = _done_map(conn, rid)
        hist = [{"key": k, "label": period_label(freq, k), "done": k in done_at}
                for k in _history_keys(freq, history_n)]
        ec = conn.execute("SELECT COUNT(*) AS c FROM bau_entries WHERE rec_id = ?", (rid,)).fetchone()["c"]
        lc = conn.execute("SELECT COUNT(*) AS c FROM bau_links WHERE rec_id = ?", (rid,)).fetchone()["c"]
        pr = conn.execute("SELECT plan_date FROM bau_periods WHERE rec_id = ? AND period_key = ?",
                          (rid, cur_key)).fetchone()
        plan_date = (pr["plan_date"] if pr else "") or ""
        done = cur_key in done_at
        period_end, days_left, ending_soon = _period_meta(freq, done)
        period_start = period_bounds(freq, today)[0].isoformat()
        out.append({
            "id": rid,
            "bau_group": r["bau_group"] or "",
            "title": r["title"],
            "notes": r["notes"] or "",
            "freq": freq,
            "cadence": cadence_text(freq),
            "priority": r["priority"] or "",
            "requester": r["requester"] or "",
            "labels": parse_labels(r["labels"]),
            "period_key": cur_key,
            "period_label": period_label(freq, cur_key),
            "done": done,
            "plan_date": plan_date,
            "period_start": period_start,
            "period_end": period_end,
            "days_left": days_left,
            "ending_soon": ending_soon,
            "history": hist,
            "entry_count": ec,
            "link_count": lc,
        })
    conn.close()
    return out


def set_bau_plan(rid, date_str):
    """Pin a BAU task's current period to a specific day. The day is clamped into
    the current period's range, so a weekly task can only be scheduled within its
    week, monthly within its month, etc. Empty string clears the plan."""
    conn = get_db()
    r = conn.execute("SELECT freq FROM recurrences WHERE id = ?", (rid,)).fetchone()
    if not r:
        conn.close()
        return list_bau()
    freq = _norm_freq(r["freq"])
    today = datetime.date.today()
    key = period_key(freq, today)
    start, end = period_bounds(freq, today)
    pd = ""
    if date_str:
        try:
            dd = datetime.date.fromisoformat(date_str)
        except (ValueError, TypeError):
            dd = today
        if dd < start:
            dd = start
        if dd > end:
            dd = end
        pd = dd.isoformat()
    conn.execute("""
        INSERT INTO bau_periods (rec_id, period_key, done, done_at, plan_date)
        VALUES (?,?,0,NULL,?)
        ON CONFLICT(rec_id, period_key) DO UPDATE SET plan_date=excluded.plan_date
    """, (rid, key, pd))
    conn.commit()
    conn.close()
    return list_bau()


def tick_bau(rid, done=None):
    """Toggle (or explicitly set) completion for a BAU task's *current* period."""
    conn = get_db()
    r = conn.execute("SELECT freq FROM recurrences WHERE id = ?", (rid,)).fetchone()
    if not r:
        conn.close()
        return list_bau()
    key = period_key(_norm_freq(r["freq"]), datetime.date.today())
    ex = conn.execute(
        "SELECT done FROM bau_periods WHERE rec_id = ? AND period_key = ?", (rid, key)
    ).fetchone()
    new_done = (not (ex and ex["done"])) if done is None else bool(done)
    conn.execute("""
        INSERT INTO bau_periods (rec_id, period_key, done, done_at) VALUES (?,?,?,?)
        ON CONFLICT(rec_id, period_key)
        DO UPDATE SET done=excluded.done, done_at=excluded.done_at
    """, (rid, key, 1 if new_done else 0, time.time() if new_done else None))
    conn.commit()
    conn.close()
    return list_bau()


def status_counts():
    """(done, total) across BAU tasks for their current period. Feeds the Work
    stats strip and the BAU tab summary."""
    tasks = list_bau(history_n=1)
    done = sum(1 for t in tasks if t["done"])
    return done, len(tasks)


# ---- BAU task detail: description, links, activity log, period history -------

EDITABLE_BAU = {"title", "bau_group", "priority", "requester", "notes", "freq"}


def update_bau(rid, data):
    fields, values = [], []
    for k, v in data.items():
        if k not in EDITABLE_BAU:
            continue
        if k == "freq":
            v = _norm_freq(v)
        fields.append(f"{k} = ?")
        values.append(v)
    if fields:
        values.append(rid)
        conn = get_db()
        conn.execute(f"UPDATE recurrences SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()
    return get_bau(rid)


def list_bau_entries(rid):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM bau_entries WHERE rec_id = ? ORDER BY created_at ASC", (rid,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_bau_entry(rid, body, attach_kind="", attach_value="", attach_label="", period_key_val=None):
    """Add a log entry to a BAU task, tagged to a period (defaults to current)."""
    now = time.time()
    conn = get_db()
    r = conn.execute("SELECT freq FROM recurrences WHERE id = ?", (rid,)).fetchone()
    freq = _norm_freq(r["freq"]) if r else "weekly"
    pk = period_key_val or period_key(freq, datetime.date.today())
    conn.execute(
        "INSERT INTO bau_entries (rec_id, body, attach_kind, attach_value, attach_label, period_key, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (rid, body, attach_kind or "", attach_value or "", attach_label or "", pk, now, now),
    )
    conn.commit()
    conn.close()
    return list_bau_entries(rid)


def update_bau_entry(eid, body):
    conn = get_db()
    conn.execute("UPDATE bau_entries SET body = ?, updated_at = ? WHERE id = ?", (body, time.time(), eid))
    conn.commit()
    conn.close()


def delete_bau_entry(eid):
    conn = get_db()
    conn.execute("DELETE FROM bau_entries WHERE id = ?", (eid,))
    conn.commit()
    conn.close()


def list_bau_links(rid):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM bau_links WHERE rec_id = ? ORDER BY created_at ASC", (rid,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_bau_link(rid, label, kind, value, note=""):
    conn = get_db()
    conn.execute(
        "INSERT INTO bau_links (rec_id, label, kind, value, note, created_at) VALUES (?,?,?,?,?,?)",
        (rid, label, kind, value, note, time.time()),
    )
    conn.commit()
    conn.close()
    return list_bau_links(rid)


def delete_bau_link(lid):
    conn = get_db()
    conn.execute("DELETE FROM bau_links WHERE id = ?", (lid,))
    conn.commit()
    conn.close()


def get_bau(rid, periods_n=12):
    """Full detail for one BAU task: its definition + description, persistent
    links, and its history grouped by period (each period showing whether it was
    done and the log entries filed against it). This is the 'see all repeats
    together' view."""
    conn = get_db()
    r = conn.execute("SELECT * FROM recurrences WHERE id = ?", (rid,)).fetchone()
    if not r:
        conn.close()
        return None
    freq = _norm_freq(r["freq"])
    today = datetime.date.today()
    cur_key = period_key(freq, today)
    done_at = _done_map(conn, rid)

    entries = [dict(e) for e in conn.execute(
        "SELECT * FROM bau_entries WHERE rec_id = ? ORDER BY created_at ASC", (rid,)
    ).fetchall()]
    links = [dict(l) for l in conn.execute(
        "SELECT * FROM bau_links WHERE rec_id = ? ORDER BY created_at ASC", (rid,)
    ).fetchall()]
    conn.close()

    # every period we know about: recent cadence periods, plus any with a tick or
    # a log entry, plus the current one — newest first.
    keys = set(_history_keys(freq, periods_n)) | set(done_at.keys()) | {cur_key}
    keys |= {e["period_key"] for e in entries if e["period_key"]}
    by_period = sorted(keys, reverse=True)

    periods = []
    for k in by_period:
        pe = [e for e in entries if (e["period_key"] or cur_key) == k]
        periods.append({
            "key": k,
            "label": period_label(freq, k),
            "done": k in done_at,
            "done_at": done_at.get(k),
            "is_current": k == cur_key,
            "entries": pe,
        })

    done_cur = cur_key in done_at
    p_start, p_end = period_bounds(freq, today)
    _, days_left, ending_soon = _period_meta(freq, done_cur)
    # plan_date for current period (entries/links conn already closed; fresh read)
    c3 = get_db()
    prow = c3.execute("SELECT plan_date FROM bau_periods WHERE rec_id = ? AND period_key = ?",
                      (rid, cur_key)).fetchone()
    c3.close()
    plan_date = (prow["plan_date"] if prow else "") or ""

    return {
        "id": rid,
        "bau_group": r["bau_group"] or "",
        "title": r["title"],
        "notes": r["notes"] or "",
        "priority": r["priority"] or "",
        "requester": r["requester"] or "",
        "freq": freq,
        "cadence": cadence_text(freq),
        "period_key": cur_key,
        "period_label": period_label(freq, cur_key),
        "done": done_cur,
        "plan_date": plan_date,
        "period_start": p_start.isoformat(),
        "period_end": p_end.isoformat(),
        "days_left": days_left,
        "ending_soon": ending_soon,
        "links": links,
        "periods": periods,
    }


# ---- one-time seed template -------------------------------------------------

def seed_template():
    """Seed a starter BAU set on first run only. Never runs if the user already
    has any recurrences, so it can't clobber real data."""
    if get_meta("bau_seeded") == "1":
        return
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) AS c FROM recurrences").fetchone()["c"]
    conn.close()
    if n > 0:
        set_meta("bau_seeded", "1")
        return

    template = []  # starts empty: add your own routines in the app
    for group, title, freq, prio in template:
        create_recurrence({"domain": "work", "bau_group": group, "title": title,
                           "freq": freq, "priority": prio})
    set_meta("bau_seeded", "1")