"""
Reporting: the Timeline showcase feed, the Work stats strip, CSV exports, and
rolling backups. Everything here is read-only over the data the other modules own,
except backups which copy the db file.
"""

import os
import io
import csv
import shutil
import datetime

from db import get_db, get_meta, set_meta, parse_labels, ts, DB_PATH, ATTACH_DIR
from core import list_items, list_entries
import bau

BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
BACKUP_KEEP = 14
BACKUP_DIR2 = os.environ.get("TRACKER_BACKUP2", "").strip()


# ---- date ranges ------------------------------------------------------------

def _range_start(rng):
    """Epoch seconds for the start of the requested window ('all' -> 0)."""
    today = datetime.date.today()
    if rng == "week":
        start = today - datetime.timedelta(days=today.weekday())
    elif rng == "month":
        start = today.replace(day=1)
    elif rng == "quarter":
        q = (today.month - 1) // 3
        start = datetime.date(today.year, q * 3 + 1, 1)
    else:
        return 0.0
    return datetime.datetime.combine(start, datetime.time()).timestamp()


# ---- timeline feed ----------------------------------------------------------

def timeline(rng="week", work_type="all", requester="all", limit=300):
    """A chronological feed of things that happened: work completed, activity-log
    entries, and BAU ticks. Filterable by window, work type, and requester."""
    start = _range_start(rng)
    conn = get_db()
    events = []

    def wt_ok(wt):
        return work_type == "all" or (wt or "") == work_type

    def who_ok(who):
        return requester == "all" or (who or "") == requester

    # completed work items
    rows = conn.execute(
        "SELECT id, title, domain, work_type, requester, updated_at "
        "FROM items WHERE status='done' AND updated_at >= ?", (start,)
    ).fetchall()
    for r in rows:
        if wt_ok(r["work_type"]) and who_ok(r["requester"]):
            events.append({
                "kind": "done", "ts": r["updated_at"], "item_id": r["id"],
                "title": r["title"] or "untitled", "domain": r["domain"],
                "work_type": r["work_type"] or "", "requester": r["requester"] or "",
                "body": "", "attach_kind": "", "attach_value": "", "attach_label": "",
            })

    # activity-log entries
    rows = conn.execute("""
        SELECT e.id, e.body, e.attach_kind, e.attach_value, e.attach_label, e.created_at,
               i.id AS item_id, i.title, i.domain, i.work_type, i.requester
        FROM entries e JOIN items i ON i.id = e.item_id
        WHERE e.created_at >= ?
    """, (start,)).fetchall()
    for r in rows:
        if wt_ok(r["work_type"]) and who_ok(r["requester"]):
            events.append({
                "kind": "log", "ts": r["created_at"], "item_id": r["item_id"],
                "title": r["title"] or "untitled", "domain": r["domain"],
                "work_type": r["work_type"] or "", "requester": r["requester"] or "",
                "body": r["body"] or "",
                "attach_kind": r["attach_kind"] or "", "attach_value": r["attach_value"] or "",
                "attach_label": r["attach_label"] or "",
            })

    # BAU ticks (treated as work_type='bau'; they carry no requester)
    if wt_ok("bau") and requester == "all":
        rows = conn.execute("""
            SELECT bp.period_key, bp.done_at, r.title, r.bau_group, r.freq
            FROM bau_periods bp JOIN recurrences r ON r.id = bp.rec_id
            WHERE bp.done = 1 AND bp.done_at >= ?
        """, (start,)).fetchall()
        for r in rows:
            events.append({
                "kind": "bau", "ts": r["done_at"], "item_id": None,
                "title": r["title"] or "BAU task", "domain": "work", "work_type": "bau",
                "requester": "", "bau_group": r["bau_group"] or "",
                "period_label": bau.period_label(r["freq"], r["period_key"]),
                "body": "", "attach_kind": "", "attach_value": "", "attach_label": "",
            })

        # BAU activity-log entries (notes/analysis filed against a BAU task)
        rows = conn.execute("""
            SELECT be.body, be.attach_kind, be.attach_value, be.attach_label, be.period_key,
                   be.created_at, r.title, r.bau_group, r.freq
            FROM bau_entries be JOIN recurrences r ON r.id = be.rec_id
            WHERE be.created_at >= ?
        """, (start,)).fetchall()
        for r in rows:
            events.append({
                "kind": "bau_log", "ts": r["created_at"], "item_id": None,
                "title": r["title"] or "BAU task", "domain": "work", "work_type": "bau",
                "requester": "", "bau_group": r["bau_group"] or "",
                "period_label": bau.period_label(r["freq"], r["period_key"]) if r["period_key"] else "",
                "body": r["body"] or "",
                "attach_kind": r["attach_kind"] or "", "attach_value": r["attach_value"] or "",
                "attach_label": r["attach_label"] or "",
            })

    conn.close()
    events.sort(key=lambda e: e["ts"] or 0, reverse=True)
    return events[:limit]


# ---- one day, for 'what did you do today?' ---------------------------------

def day_log(date):
    """Everything that happened on one calendar day: what was finished, notes written,
    routines ticked, things pushed, and what was still open."""
    try:
        d = datetime.date.fromisoformat(date)
    except (ValueError, TypeError):
        d = datetime.date.today()
    start = datetime.datetime.combine(d, datetime.time()).timestamp()
    end = start + 86400
    iso = d.isoformat()
    conn = get_db()
    par = "(SELECT p.title FROM items p WHERE p.id = i.parent_id) AS parent"
    done = [dict(r) for r in conn.execute(
        f"SELECT i.id, i.title, i.work_type, i.outcome, i.dropped, i.completed_at AS ts, {par} FROM items i "
        "WHERE i.status = 'done' AND COALESCE(i.rec_id,0) = 0 AND i.completed_at >= ? AND i.completed_at < ? "
        "ORDER BY i.completed_at", (start, end)).fetchall()]
    notes = []
    for r in conn.execute(
            f"SELECT e.body, e.created_at AS ts, e.channel, i.id, i.title, {par} FROM entries e JOIN items i ON i.id = e.item_id "
            "WHERE e.created_at >= ? AND e.created_at < ? ORDER BY e.created_at", (start, end)).fetchall():
        b = (r["body"] or "").strip()
        if not b or b.startswith(("Linked:", "Next cycle", "Outcome:", "Won't do")):
            continue
        notes.append(dict(r))
    bau_done = [dict(r) for r in conn.execute(
        "SELECT r.title, bp.done_at AS ts FROM bau_periods bp JOIN recurrences r ON r.id = bp.rec_id "
        "WHERE bp.done = 1 AND bp.done_at >= ? AND bp.done_at < ?", (start, end)).fetchall()]
    pushed = [dict(r) for r in conn.execute(
        "SELECT s.reason, s.to_date, s.created_at AS ts, i.id, i.title FROM slips s JOIN items i ON i.id = s.item_id "
        "WHERE s.created_at >= ? AND s.created_at < ? ORDER BY s.created_at", (start, end)).fetchall()]
    open_rows = [dict(r) for r in conn.execute(
        f"SELECT i.id, i.title, i.status, i.plan_date, {par} FROM items i WHERE i.domain = 'work' AND i.status != 'done' "
        "AND COALESCE(i.rec_id,0) = 0 AND i.work_type != 'project' AND (i.plan_date = ? "
        + ("OR i.status = 'doing' " if iso == datetime.date.today().isoformat() else "") + ") ORDER BY i.status = 'doing' DESC, i.created_at",
        (iso,)).fetchall()]
    conn.close()
    return {"date": iso, "done": done, "notes": notes, "bau": bau_done, "pushed": pushed, "open": open_rows}


# ---- work stats strip -------------------------------------------------------

def work_stats():
    """Small dashboard for the Work tab header."""
    week_start = _range_start("week")
    conn = get_db()
    done_week = conn.execute(
        "SELECT COUNT(*) AS c FROM items WHERE domain='work' AND status='done' AND COALESCE(dropped,0)=0 AND updated_at >= ?",
        (week_start,)
    ).fetchone()["c"]
    open_work = conn.execute(
        "SELECT COUNT(*) AS c FROM items WHERE domain='work' AND status NOT IN ('done')"
    ).fetchone()["c"]
    today_iso = datetime.date.today().isoformat()
    overdue = conn.execute(
        "SELECT COUNT(*) AS c FROM items WHERE domain='work' AND status!='done' "
        "AND due != '' AND due < ?", (today_iso,)
    ).fetchone()["c"]
    conn.close()
    bau_done, bau_total = bau.status_counts()
    return {
        "done_week": done_week,
        "open_work": open_work,
        "overdue": overdue,
        "bau_done": bau_done,
        "bau_total": bau_total,
    }


# ---- CSV export -------------------------------------------------------------

def _log_text(item_id):
    parts = []
    for e in list_entries(item_id):
        a = ""
        if e.get("attach_value"):
            a = f" [{e.get('attach_kind') or 'link'}: {e.get('attach_label') or e['attach_value']}]"
        parts.append(f"[{ts(e['created_at'])}] {e['body']}{a}")
    return " || ".join(parts)


def export_csv(domain):
    out = io.StringIO()
    w = csv.writer(out)
    items = list_items(domain)
    if domain == "work":
        w.writerow(["id", "title", "work_type", "status", "priority", "labels",
                    "who_asked", "source", "due", "est_minutes", "hours_spent",
                    "entries", "links", "created", "updated", "log",
                    "workstream", "parent_id", "completed", "outcome", "pushed_times"])
        for it in items:
            w.writerow([it["id"], it["title"], it.get("work_type", ""), it["status"],
                        it["priority"], "; ".join(it["labels"]), it["requester"], it["source"],
                        it["due"], it["est_minutes"], round((it["seconds_spent"] or 0) / 3600, 2),
                        it["entry_count"], it["link_count"], ts(it["created_at"]),
                        ts(it["updated_at"]), _log_text(it["id"]),
                        it.get("workstream", ""), it.get("parent_id") or "",
                        ts(it["completed_at"]) if it.get("completed_at") else "",
                        it.get("outcome", ""), it.get("slip_count", 0)])
    elif domain == "people":
        w.writerow(["id", "name", "role", "org", "labels", "notes", "conversations",
                    "created", "updated", "log"])
        for it in items:
            w.writerow([it["id"], it["title"], it["subtopic"], it["topic"],
                        "; ".join(it["labels"]), it["notes"], it["entry_count"],
                        ts(it["created_at"]), ts(it["updated_at"]), _log_text(it["id"])])
    else:  # learning
        w.writerow(["id", "title", "status", "topic", "subtopic", "labels", "timeline",
                    "takeaway", "shareable", "hours_spent", "created", "updated", "log"])
        for it in items:
            w.writerow([it["id"], it["title"], it["status"], it["topic"], it["subtopic"],
                        "; ".join(it["labels"]), it["due"], it["takeaway"],
                        "yes" if it["shareable"] else "", round((it["seconds_spent"] or 0) / 3600, 2),
                        ts(it["created_at"]), ts(it["updated_at"]), _log_text(it["id"])])
    return out.getvalue()


def export_bau():
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["group", "task", "cadence", "current_period", "done_this_period",
                "recent_history"])
    for t in bau.list_bau():
        hist = "; ".join(f"{h['label']}={'✓' if h['done'] else '·'}" for h in t["history"])
        w.writerow([t["bau_group"], t["title"], t["cadence"], t["period_label"],
                    "yes" if t["done"] else "no", hist])
    return out.getvalue()


def export_questions():
    import questions
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "question", "topic", "ask_who", "what_to_ask", "status", "asked",
                "check_ins", "answer", "answered_by", "answered", "created"])
    for q in questions.list_questions():
        w.writerow([q["id"], q["question"], q["topic"], q["ask_who"], q["what_to_ask"],
                    q["status"], ts(q["asked_at"]) if q["asked_at"] else "", q["check_count"],
                    q["answer"], q["answered_by"],
                    ts(q["answered_at"]) if q["answered_at"] else "", ts(q["created_at"])])
    return out.getvalue()


# ---- backups ----------------------------------------------------------------

def _write_backup(dirpath):
    os.makedirs(dirpath, exist_ok=True)
    name = "tracker-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".db"
    dst = os.path.join(dirpath, name)
    shutil.copy2(DB_PATH, dst)
    files = sorted(f for f in os.listdir(dirpath) if f.startswith("tracker-") and f.endswith(".db"))
    for f in files[:-BACKUP_KEEP]:
        try:
            os.remove(os.path.join(dirpath, f))
        except OSError:
            pass
    return dst


def _mirror_attachments(dirpath):
    """Uploaded files never change (they are named by content hash), so the backup just
    needs any that it doesn't have yet."""
    if not os.path.isdir(ATTACH_DIR):
        return
    dst = os.path.join(dirpath, "attachments")
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(ATTACH_DIR):
        target = os.path.join(dst, f)
        if not os.path.exists(target):
            shutil.copy2(os.path.join(ATTACH_DIR, f), target)


def make_backup():
    if not os.path.exists(DB_PATH):
        return None
    primary = None
    try:
        primary = _write_backup(BACKUP_DIR)
        _mirror_attachments(BACKUP_DIR)
    except OSError:
        pass
    if BACKUP_DIR2:
        try:
            _write_backup(BACKUP_DIR2)
            _mirror_attachments(BACKUP_DIR2)
        except OSError:
            pass
    return primary


def maybe_daily_backup():
    today = datetime.date.today().isoformat()
    if get_meta("last_backup_date") != today:
        if make_backup():
            set_meta("last_backup_date", today)