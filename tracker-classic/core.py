"""
Core domain logic: items, the activity log (entries, now with attachments),
links/resources, timers, cross-note connections, search, and the day agenda.
"""

import os
import sys
import time
import json
import subprocess
import datetime

from db import get_db, row_to_dict, parse_labels

# Fields a client is allowed to update directly on an item.
EDITABLE = {
    "title", "status", "priority", "requester", "source", "due", "work_type",
    "topic", "subtopic", "takeaway", "shareable", "notes", "labels",
    "est_minutes", "plan_date",
}

# Default landing status when a new item is captured in each domain.
DEFAULT_STATUS = {"work": "inbox", "learning": "learning", "people": "contact", "ideas": "open"}


# ---- items ------------------------------------------------------------------

def list_items(domain):
    conn = get_db()
    rows = conn.execute("""
        SELECT i.*,
          (SELECT COUNT(*) FROM entries e  WHERE e.item_id = i.id) AS entry_count,
          (SELECT COUNT(*) FROM links   l  WHERE l.item_id = i.id) AS link_count,
          (SELECT group_concat(e2.body, ' ') FROM entries e2 WHERE e2.item_id = i.id) AS log_blob
        FROM items i WHERE domain = ?
        ORDER BY (status='done'), created_at DESC
    """, (domain,)).fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


def get_item(item_id):
    conn = get_db()
    r = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return row_to_dict(r) if r else None


def create_item(data):
    now = time.time()
    domain = data.get("domain", "work")
    status = data.get("status") or DEFAULT_STATUS.get(domain, "inbox")
    wtype = data.get("work_type", "") if domain in ("work", "ideas") else ""
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO items (domain, work_type, title, status, topic, requester, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (domain, wtype, data.get("title", "").strip(), status,
         data.get("topic", "").strip(), data.get("requester", "").strip(), now, now),
    )
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return get_item(item_id)


def update_item(item_id, data):
    fields, values = [], []
    for k, v in data.items():
        if k not in EDITABLE:
            continue
        if k == "shareable":
            v = 1 if v else 0
        elif k == "est_minutes":
            try:
                v = int(v or 0)
            except (ValueError, TypeError):
                v = 0
        elif k == "labels":
            v = json.dumps(v if isinstance(v, list) else parse_labels(v))
        fields.append(f"{k} = ?")
        values.append(v)
    if not fields:
        return get_item(item_id)
    fields.append("updated_at = ?")
    values.append(time.time())
    values.append(item_id)
    conn = get_db()
    conn.execute(f"UPDATE items SET {', '.join(fields)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_item(item_id)


def delete_item(item_id):
    conn = get_db()
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM entries WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM links WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM connections WHERE a_id = ? OR b_id = ?", (item_id, item_id))
    conn.commit()
    conn.close()


def duplicate_item(item_id):
    """Copy an item's descriptive fields into a brand-new one (fresh status, no
    timer, no log/links). Handy for near-identical tasks you'll re-tag/reassign."""
    it = get_item(item_id)
    if not it:
        return None
    now = time.time()
    domain = it["domain"]
    status = DEFAULT_STATUS.get(domain, "inbox")
    conn = get_db()
    cur = conn.execute("""
        INSERT INTO items
        (domain, work_type, title, status, priority, requester, source, due,
         topic, subtopic, takeaway, shareable, notes, labels, est_minutes, created_at, updated_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        domain, it.get("work_type", ""), (it["title"] + " (copy)").strip(), status,
        it["priority"], it["requester"], it["source"], it["due"], it["topic"],
        it["subtopic"], it["takeaway"], 1 if it["shareable"] else 0, it["notes"],
        json.dumps(it["labels"]), it["est_minutes"], now, now,
    ))
    conn.commit()
    nid = cur.lastrowid
    conn.close()
    return get_item(nid)


def promote_to_work(idea_id):
    """Turn an idea into a Work item and link the two, so acting on an idea never
    means retyping it. Question -> Adhoc, Improvement -> Initiative, Automation
    stays Automation."""
    it = get_item(idea_id)
    if not it or it["domain"] != "ideas":
        return None
    kindmap = {"question": "adhoc", "improvement": "initiative", "automation": "automation"}
    wt = kindmap.get(it.get("work_type", ""), "initiative")
    now = time.time()
    conn = get_db()
    cur = conn.execute("""
        INSERT INTO items
        (domain, work_type, title, status, priority, requester, source, due,
         topic, subtopic, takeaway, shareable, notes, labels, est_minutes, created_at, updated_at)
        VALUES ('work',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        wt, it["title"], "inbox", it["priority"], it["requester"], it["source"], it["due"],
        it["topic"], it["subtopic"], it["takeaway"], 1 if it["shareable"] else 0, it["notes"],
        json.dumps(it["labels"]), it["est_minutes"], now, now,
    ))
    conn.commit()
    nid = cur.lastrowid
    conn.close()
    create_connection(idea_id, nid, "promoted to work")
    return get_item(nid)


def distinct_labels(domain):
    conn = get_db()
    rows = conn.execute(
        "SELECT labels FROM items WHERE domain = ? AND labels != ''", (domain,)
    ).fetchall()
    conn.close()
    seen = []
    for r in rows:
        for lab in parse_labels(r["labels"]):
            if lab not in seen:
                seen.append(lab)
    return sorted(seen, key=str.lower)


def distinct_requesters():
    """Known requesters across all work items, for the drawer autocomplete."""
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT requester FROM items WHERE domain='work' AND requester != '' "
        "ORDER BY requester COLLATE NOCASE"
    ).fetchall()
    conn.close()
    return [r["requester"] for r in rows]


# ---- timers -----------------------------------------------------------------

def timer_start(item_id):
    conn = get_db()
    r = conn.execute("SELECT timer_running FROM items WHERE id = ?", (item_id,)).fetchone()
    if r and not r["timer_running"]:
        now = time.time()
        conn.execute(
            "UPDATE items SET timer_running = 1, timer_started_at = ?, updated_at = ? WHERE id = ?",
            (now, now, item_id),
        )
        conn.commit()
    conn.close()
    return get_item(item_id)


def timer_stop(item_id):
    conn = get_db()
    r = conn.execute(
        "SELECT timer_running, timer_started_at, seconds_spent FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    if r and r["timer_running"] and r["timer_started_at"]:
        elapsed = int(time.time() - r["timer_started_at"])
        new_total = (r["seconds_spent"] or 0) + max(elapsed, 0)
        conn.execute(
            "UPDATE items SET timer_running = 0, timer_started_at = NULL, seconds_spent = ?, updated_at = ? WHERE id = ?",
            (new_total, time.time(), item_id),
        )
        conn.commit()
    conn.close()
    return get_item(item_id)


# ---- entries (activity log, with optional attachment) -----------------------

def list_entries(item_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM entries WHERE item_id = ? ORDER BY created_at ASC", (item_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_entry(item_id, body, attach_kind="", attach_value="", attach_label=""):
    now = time.time()
    conn = get_db()
    conn.execute(
        "INSERT INTO entries (item_id, body, attach_kind, attach_value, attach_label, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (item_id, body, attach_kind or "", attach_value or "", attach_label or "", now, now),
    )
    conn.execute("UPDATE items SET updated_at = ? WHERE id = ?", (now, item_id))
    conn.commit()
    conn.close()
    return list_entries(item_id)


def update_entry(entry_id, body):
    conn = get_db()
    conn.execute(
        "UPDATE entries SET body = ?, updated_at = ? WHERE id = ?",
        (body, time.time(), entry_id),
    )
    conn.commit()
    conn.close()


def delete_entry(entry_id):
    conn = get_db()
    conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()


# ---- links / resources ------------------------------------------------------

def list_links(item_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM links WHERE item_id = ? ORDER BY created_at ASC", (item_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_link(item_id, label, kind, value, note=""):
    conn = get_db()
    conn.execute(
        "INSERT INTO links (item_id, label, kind, value, note, created_at) VALUES (?,?,?,?,?,?)",
        (item_id, label, kind, value, note, time.time()),
    )
    conn.commit()
    conn.close()
    return list_links(item_id)


def delete_link(link_id):
    conn = get_db()
    conn.execute("DELETE FROM links WHERE id = ?", (link_id,))
    conn.commit()
    conn.close()


def list_resources(domain):
    conn = get_db()
    rows = conn.execute("""
        SELECT l.id, l.label, l.kind, l.value, l.note, l.item_id, i.title AS item_title, i.status
        FROM links l JOIN items i ON i.id = l.item_id
        WHERE i.domain = ? ORDER BY l.created_at DESC
    """, (domain,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def open_local(path):
    path = os.path.expanduser(path.strip())
    if not os.path.exists(path):
        return False, "Not found on this machine: " + path
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return True, "opened"
    except Exception as e:
        return False, str(e)


# ---- connections (link related notes across tabs) ---------------------------

def list_connections(item_id):
    conn = get_db()
    rows = conn.execute("""
        SELECT c.id, c.label, c.a_id, c.b_id,
          CASE WHEN c.a_id = ? THEN c.b_id ELSE c.a_id END AS other_id
        FROM connections c WHERE c.a_id = ? OR c.b_id = ?
        ORDER BY c.created_at DESC
    """, (item_id, item_id, item_id)).fetchall()
    out = []
    for r in rows:
        it = conn.execute(
            "SELECT id, title, domain, status FROM items WHERE id = ?", (r["other_id"],)
        ).fetchone()
        if it:
            out.append({"id": r["id"], "label": r["label"], "other_id": r["other_id"],
                        "title": it["title"], "domain": it["domain"], "status": it["status"]})
    conn.close()
    return out


def create_connection(a, b, label=""):
    try:
        a, b = int(a), int(b)
    except (ValueError, TypeError):
        return {"ok": False}
    if a == b:
        return {"ok": False}
    if a > b:
        a, b = b, a
    conn = get_db()
    ex = conn.execute("SELECT id FROM connections WHERE a_id = ? AND b_id = ?", (a, b)).fetchone()
    if ex:
        if label:
            conn.execute("UPDATE connections SET label = ? WHERE id = ?", (label, ex["id"]))
            conn.commit()
        conn.close()
        return {"ok": True}
    conn.execute(
        "INSERT INTO connections (a_id, b_id, label, created_at) VALUES (?,?,?,?)",
        (a, b, label, time.time()),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


def update_connection(cid, label):
    conn = get_db()
    conn.execute("UPDATE connections SET label = ? WHERE id = ?", (label, cid))
    conn.commit()
    conn.close()


def delete_connection(cid):
    conn = get_db()
    conn.execute("DELETE FROM connections WHERE id = ?", (cid,))
    conn.commit()
    conn.close()


# ---- search & agenda --------------------------------------------------------

def search_items(q, limit=12):
    q = (q or "").strip().lower()
    conn = get_db()
    rows = conn.execute(
        "SELECT id, title, domain FROM items ORDER BY updated_at DESC"
    ).fetchall()
    conn.close()
    out = []
    for r in rows:
        if not q or q in (r["title"] or "").lower():
            out.append({"id": r["id"], "title": r["title"], "domain": r["domain"]})
        if len(out) >= limit:
            break
    return out


def agenda(date):
    conn = get_db()
    planned = conn.execute(
        "SELECT id, title, domain, work_type, status, due, plan_date, priority, labels "
        "FROM items WHERE plan_date = ? ORDER BY (status='done'), domain", (date,)
    ).fetchall()
    due = conn.execute(
        "SELECT id, title, domain, status FROM items WHERE due = ? AND status != 'done' "
        "AND (plan_date IS NULL OR plan_date = '') ORDER BY domain", (date,)
    ).fetchall()
    conn.close()
    return {
        "planned": [{"id": r["id"], "title": r["title"], "domain": r["domain"],
                     "work_type": r["work_type"], "status": r["status"], "due": r["due"],
                     "priority": r["priority"], "labels": parse_labels(r["labels"])} for r in planned],
        "due": [{"id": r["id"], "title": r["title"], "domain": r["domain"],
                 "status": r["status"]} for r in due],
    }


# ---- bookmarks (standalone Resources library) -------------------------------

def _bm_row(r):
    d = dict(r)
    d["labels"] = parse_labels(d.get("labels"))
    return d


def list_bookmarks():
    conn = get_db()
    rows = conn.execute("SELECT * FROM bookmarks ORDER BY created_at DESC").fetchall()
    conn.close()
    return [_bm_row(r) for r in rows]


def create_bookmark(data):
    now = time.time()
    labels = data.get("labels", [])
    labels = json.dumps(labels if isinstance(labels, list) else parse_labels(labels))
    conn = get_db()
    conn.execute(
        "INSERT INTO bookmarks (title, kind, value, note, labels, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (data.get("title", "").strip(), data.get("kind", "url"),
         data.get("value", "").strip(), data.get("note", "").strip(), labels, now, now),
    )
    conn.commit()
    conn.close()
    return list_bookmarks()


def update_bookmark(bid, data):
    fields, vals = [], []
    for k in ("title", "kind", "value", "note", "labels"):
        if k not in data:
            continue
        v = data[k]
        if k == "labels":
            v = json.dumps(v if isinstance(v, list) else parse_labels(v))
        fields.append(f"{k} = ?")
        vals.append(v)
    if not fields:
        return list_bookmarks()
    fields.append("updated_at = ?")
    vals.append(time.time())
    vals.append(bid)
    conn = get_db()
    conn.execute(f"UPDATE bookmarks SET {', '.join(fields)} WHERE id = ?", vals)
    conn.commit()
    conn.close()
    return list_bookmarks()


def delete_bookmark(bid):
    conn = get_db()
    conn.execute("DELETE FROM bookmarks WHERE id = ?", (bid,))
    conn.commit()
    conn.close()
    return list_bookmarks()