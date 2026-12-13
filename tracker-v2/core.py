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
import attachments

# Fields a client is allowed to update directly on an item.
EDITABLE = {
    "title", "status", "priority", "requester", "source", "due", "work_type",
    "topic", "subtopic", "takeaway", "shareable", "notes", "labels",
    "est_minutes", "plan_date", "workstream", "parent_id", "prev_id", "prev_label", "boss", "outcome",
    "waiting_on", "chase_date", "repeat_days", "plan_time", "meet_date",
}

# Default landing status when a new item is captured in each domain.
DEFAULT_STATUS = {"work": "inbox", "learning": "learning", "people": "contact", "ideas": "open"}


# ---- items ------------------------------------------------------------------

def list_items(domain):
    conn = get_db()
    rows = conn.execute("""
        SELECT i.*,
          (SELECT COUNT(*) FROM entries e  WHERE e.item_id = i.id) AS entry_count,
          (SELECT COUNT(*) FROM attachments a WHERE a.item_id = i.id) AS link_count,
          (SELECT COUNT(*) FROM items c WHERE c.parent_id = i.id AND c.work_type != 'label') AS sub_total,
          (SELECT COUNT(*) FROM items c WHERE c.parent_id = i.id AND c.status = 'done' AND c.work_type != 'label') AS sub_done,
          (SELECT e.body FROM entries e WHERE e.item_id = i.id ORDER BY e.created_at DESC LIMIT 1) AS last_entry,
          (SELECT MAX(e.created_at) FROM entries e WHERE e.item_id = i.id) AS last_entry_at,
          (SELECT COUNT(*) FROM slips s WHERE s.item_id = i.id) AS slip_count,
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
    wtype = data.get("work_type", "") if domain in ("work", "ideas") or (domain == "people" and data.get("work_type") == "dl") else ""
    parent = int(data.get("parent_id") or 0)
    # a new step follows the last block of its chain unless the caller says otherwise
    prev = int(data.get("prev_id") or 0) if "prev_id" in data else _tail_block(parent)
    ws = add_workstream(data.get("workstream")) or ""
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO items (domain, work_type, title, status, topic, requester, parent_id, prev_id, "
        "workstream, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (domain, wtype, data.get("title", "").strip(), status,
         data.get("topic", "").strip(), data.get("requester", "").strip(),
         parent, prev, ws, now, now),
    )
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return get_item(item_id)


def update_item(item_id, data):
    if "prev_id" in data:
        # re-wiring a step: the new predecessor must be in the same chain and can't
        # already come after this step (that would make a loop)
        it, new_prev, ok = get_item(item_id), int(data["prev_id"] or 0), True
        if new_prev and it:
            pv = get_item(new_prev)
            ok = bool(pv) and pv["parent_id"] == it["parent_id"] and new_prev != item_id
            p, hops = new_prev, 0
            while ok and p and hops < 1000:
                if p == item_id:
                    ok = False
                p = (get_item(p) or {}).get("prev_id") or 0
                hops += 1
        if not ok:
            data = {k: v for k, v in data.items() if k != "prev_id"}
    before = get_item(item_id) if data.get("status") == "done" else None
    fields, values = [], []
    for k, v in data.items():
        if k not in EDITABLE:
            continue
        if k in ("shareable", "boss"):
            v = 1 if v else 0
        elif k == "workstream":
            v = add_workstream(v) or ""
        elif k in ("parent_id", "prev_id"):
            v = int(v or 0)
        elif k == "repeat_days":
            try:
                v = max(0, int(v or 0))
            except (ValueError, TypeError):
                v = 0
        elif k == "est_minutes":
            try:
                v = int(v or 0)
            except (ValueError, TypeError):
                v = 0
        elif k == "labels":
            v = json.dumps(v if isinstance(v, list) else parse_labels(v))
        fields.append(f"{k} = ?")
        values.append(v)
    if data.get("status") == "doing" and "plan_date" not in data:
        cur = get_item(item_id)
        if cur and cur.get("work_type") != "project" and not cur.get("plan_date") and not cur.get("rec_id"):
            fields.append("plan_date = ?")
            values.append(datetime.date.today().isoformat())   # started it = it is on today's plan
    if data.get("meet_date") and "plan_date" not in data and data["meet_date"] >= datetime.date.today().isoformat():
        cur = get_item(item_id)
        if cur and not cur.get("plan_date") and cur.get("status") != "done":
            fields.append("plan_date = ?")
            values.append(data["meet_date"])      # an upcoming meeting shows on Today that day
    if "plan_date" in data and not data["plan_date"]:
        fields.append("plan_time = ''")       # no day, no time
    if "status" in data and data["status"] != "waiting":
        fields.append("waiting_on = ''")      # leaving Waiting clears who/when to chase
        fields.append("chase_date = ''")
    if "status" in data:
        # completed_at is set once, when an item first lands in done, and cleared on reopen
        if data["status"] == "done":
            fields.append("completed_at = COALESCE(completed_at, ?)")
            values.append(time.time())
        else:
            fields.append("completed_at = NULL")
            fields.append("dropped = 0")
    if not fields:
        return get_item(item_id)
    fields.append("updated_at = ?")
    values.append(time.time())
    values.append(item_id)
    conn = get_db()
    conn.execute(f"UPDATE items SET {', '.join(fields)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    out = get_item(item_id)
    # a repeating item (e.g. the bi-weekly deck) spawns its next cycle when it is finished
    if before and before["status"] != "done" and (before.get("repeat_days") or 0) > 0 and not before["parent_id"]:
        nxt = spawn_next_cycle(before)
        if nxt and out:
            out["next_cycle"] = {"id": nxt["id"], "plan_date": nxt["plan_date"]}
    # the last open step of a chain just got finished: tell the caller so it can offer to complete the chain
    if out and data.get("status") == "done" and before and before["status"] != "done" and before["parent_id"]:
        conn = get_db()
        # first: the step this one follows, if everything after it is now done
        pv = conn.execute("SELECT id, title, status FROM items WHERE id = ? AND parent_id = ?",
                          (before["prev_id"], before["parent_id"])).fetchone() if before["prev_id"] else None
        if pv and pv["status"] != "done":
            seen, stack, open_left = set(), [pv["id"]], 0
            while stack:
                cur_id = stack.pop()
                for k in conn.execute("SELECT id, status FROM items WHERE parent_id = ? AND prev_id = ?",
                                      (before["parent_id"], cur_id)).fetchall():
                    if k["id"] in seen:
                        continue
                    seen.add(k["id"])
                    stack.append(k["id"])
                    if k["status"] != "done":
                        open_left += 1
            if open_left == 0:
                conn.close()
                out["chain_complete"] = {"id": pv["id"], "title": pv["title"], "kind": "branch"}
                return out
        par = conn.execute("SELECT id, title, status, rec_id FROM items WHERE id = ?", (before["parent_id"],)).fetchone()
        left = conn.execute("SELECT COUNT(*) AS c FROM items WHERE parent_id = ? AND status != 'done'",
                            (before["parent_id"],)).fetchone()["c"]
        conn.close()
        if par and par["status"] != "done" and not par["rec_id"] and left == 0:
            out["chain_complete"] = {"id": par["id"], "title": par["title"]}
    return out


def spawn_next_cycle(it):
    """Copy a finished repeating item (and its steps, reset to to-do) as the next cycle,
    planned `repeat_days` from today. The date is only a default: push or prepone it."""
    days = int(it.get("repeat_days") or 0)
    if days <= 0:
        return None
    today = datetime.date.today()
    nxt = (today + datetime.timedelta(days=days)).isoformat()
    now = time.time()
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO items (domain, work_type, title, status, priority, requester, source, notes, labels, "
        "workstream, boss, repeat_days, plan_date, due, meet_date, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (it["domain"], it["work_type"], it["title"], "backlog", it["priority"], it["requester"], it["source"],
         it["notes"], json.dumps(it["labels"]), it["workstream"], 1 if it.get("boss") else 0, days, nxt,
         nxt if it.get("due") else "", nxt if it["work_type"] == "meeting" else "", now, now))
    new_id = cur.lastrowid
    mapping = {}
    # a repeating meeting only carries its unfinished action items into the next one
    open_only = " AND status != 'done'" if it["work_type"] == "meeting" else ""
    kids = conn.execute("SELECT * FROM items WHERE parent_id = ? AND COALESCE(dropped,0) = 0" + open_only + " ORDER BY id",
                        (it["id"],)).fetchall()
    for k in kids:
        c = conn.execute(
            "INSERT INTO items (domain, work_type, title, status, workstream, parent_id, prev_id, prev_label, "
            "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (k["domain"], k["work_type"], k["title"], "todo", k["workstream"], new_id, 0, k["prev_label"] or "", now, now))
        mapping[k["id"]] = c.lastrowid
    for k in kids:
        if k["prev_id"] in mapping:
            conn.execute("UPDATE items SET prev_id = ? WHERE id = ?", (mapping[k["prev_id"]], mapping[k["id"]]))
    conn.commit()
    conn.close()
    create_entry(new_id, f"Next cycle, created when the one finished on {today.isoformat()} was marked done. "
                         f"Planned for {nxt}; push or prepone it whenever the ask changes.")
    return get_item(new_id)


def delete_item(item_id):
    conn = get_db()
    it = conn.execute("SELECT prev_id FROM items WHERE id = ?", (item_id,)).fetchone()
    children = [r["id"] for r in conn.execute("SELECT id FROM items WHERE parent_id = ?", (item_id,)).fetchall()]
    if it:
        # splice the chain: whatever followed this block now follows its predecessor
        conn.execute("UPDATE items SET prev_id = ? WHERE prev_id = ?", (it["prev_id"] or 0, item_id))
    conn.execute("DELETE FROM block_links WHERE from_id = ? OR to_id = ?", (item_id, item_id))
    conn.execute("DELETE FROM dl_members WHERE dl_id = ? OR person_id = ?", (item_id, item_id))
    conn.commit()
    conn.close()
    attachments.delete_for_item(item_id)
    for c in children:
        delete_item(c)
    conn = get_db()
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM entries WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM links WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM connections WHERE a_id = ? OR b_id = ?", (item_id, item_id))
    conn.commit()
    conn.close()


def merge_item(src_id, dst_id, title=None):
    """Fold step `src` into step `dst`: its log, files, connections and follow-up steps
    move across, then `src` is removed. Returns the surviving item or {"error"}."""
    src, dst = get_item(src_id), get_item(dst_id)
    if not src or not dst or src_id == dst_id:
        return {"error": "Pick a different step to merge into."}
    if src["parent_id"] != dst["parent_id"]:
        return {"error": "Both steps must be in the same chain."}
    p, hops = dst_id, 0                      # dst must not come after src (that would loop)
    while p and hops < 1000:
        if p == src_id:
            return {"error": "That step comes after this one, so they can't be merged."}
        p = (get_item(p) or {}).get("prev_id") or 0
        hops += 1
    conn = get_db()
    q = conn.execute
    q("UPDATE entries SET item_id = ? WHERE item_id = ?", (dst_id, src_id))
    q("UPDATE attachments SET item_id = ? WHERE item_id = ?", (dst_id, src_id))
    q("UPDATE links SET item_id = ? WHERE item_id = ?", (dst_id, src_id))
    for a, b in (("from_id", "to_id"), ("to_id", "from_id")):
        for r in q(f"SELECT id, {b} AS other FROM block_links WHERE {a} = ?", (src_id,)).fetchall():
            dup = q(f"SELECT id FROM block_links WHERE {a} = ? AND {b} = ?", (dst_id, r["other"])).fetchone()
            if r["other"] == dst_id or dup:
                q("DELETE FROM block_links WHERE id = ?", (r["id"],))
            else:
                q(f"UPDATE block_links SET {a} = ? WHERE id = ?", (dst_id, r["id"]))
    for a, b in (("a_id", "b_id"), ("b_id", "a_id")):
        for r in q(f"SELECT id, {b} AS other FROM connections WHERE {a} = ?", (src_id,)).fetchall():
            if r["other"] == dst_id:
                q("DELETE FROM connections WHERE id = ?", (r["id"],))
            else:
                q(f"UPDATE connections SET {a} = ? WHERE id = ?", (dst_id, r["id"]))
    # steps that followed src now follow dst; if dst itself followed src, it takes src's place
    q("UPDATE items SET prev_id = ? WHERE prev_id = ? AND id != ?", (dst_id, src_id, dst_id))
    if dst["prev_id"] == src_id:
        q("UPDATE items SET prev_id = ? WHERE id = ?", (src["prev_id"] or 0, dst_id))
    q("UPDATE items SET parent_id = ? WHERE parent_id = ?", (dst_id, src_id))
    notes = "\n\n".join(x for x in ((dst["notes"] or "").strip(), (src["notes"] or "").strip()) if x)
    q("UPDATE items SET notes = ?, seconds_spent = seconds_spent + ?, updated_at = ? WHERE id = ?",
      (notes, src["seconds_spent"] or 0, time.time(), dst_id))
    if title and title.strip():
        q("UPDATE items SET title = ? WHERE id = ?", (title.strip(), dst_id))
    if dst["status"] == "done" and src["status"] != "done" and not src["dropped"]:
        q("UPDATE items SET status = ?, completed_at = NULL WHERE id = ?", (src["status"], dst_id))
    q("DELETE FROM items WHERE id = ?", (src_id,))
    conn.commit()
    conn.close()
    create_entry(dst_id, f"Merged the step \u201c{src['title']}\u201d into this one.")
    return get_item(dst_id)


def set_label(item_id, on=True):
    """A step that is only a heading for grouping (no status, never on Today). Stored as a
    finished step so every 'is everything done?' check ignores it."""
    conn = get_db()
    if on:
        conn.execute("UPDATE items SET work_type='label', status='done', plan_date='', plan_time='', waiting_on='', "
                     "chase_date='', completed_at=NULL, updated_at=? WHERE id=?", (time.time(), item_id))
    else:
        conn.execute("UPDATE items SET work_type='', status='todo', completed_at=NULL, updated_at=? WHERE id=?",
                     (time.time(), item_id))
    conn.commit()
    conn.close()
    return get_item(item_id)


def dl_members():
    conn = get_db()
    rows = conn.execute("SELECT dl_id, person_id FROM dl_members").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def dl_set(dl_id, person_id, on=True):
    conn = get_db()
    if on:
        conn.execute("INSERT OR IGNORE INTO dl_members (dl_id, person_id) VALUES (?,?)", (dl_id, person_id))
    else:
        conn.execute("DELETE FROM dl_members WHERE dl_id = ? AND person_id = ?", (dl_id, person_id))
    conn.commit()
    conn.close()
    return dl_members()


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
    out = [dict(r) for r in rows]
    by_entry = {}
    for a in attachments.list_attachments(item_id):
        if a["entry_id"]:
            by_entry.setdefault(a["entry_id"], []).append(a)
    for e in out:
        e["attachments"] = by_entry.get(e["id"], [])
    return out


def create_entry(item_id, body, attach_kind="", attach_value="", attach_label="", channel=""):
    now = time.time()
    conn = get_db()
    conn.execute(
        "INSERT INTO entries (item_id, body, attach_kind, attach_value, attach_label, channel, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (item_id, body, attach_kind or "", attach_value or "", attach_label or "", channel or "", now, now),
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
    # files attached to the entry stay, as standalone attachments of the item
    conn.execute("UPDATE attachments SET entry_id = 0 WHERE entry_id = ?", (entry_id,))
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
    """Every file / folder / link / screenshot attached to the tasks of a domain."""
    conn = get_db()
    rows = conn.execute("""
        SELECT a.id, a.name AS label, a.kind, a.value, a.summary AS note, a.stored, a.item_id,
               i.title AS item_title, i.status
        FROM attachments a JOIN items i ON i.id = a.item_id
        WHERE i.domain = ? ORDER BY a.created_at DESC
    """, (domain,)).fetchall()
    conn.close()
    out = []
    for r in rows:
        d = dict(r)
        if d.pop("stored"):
            d["kind"], d["value"] = "url", f"/api/attachments/{d['id']}/file"
        out.append(d)
    return out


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


_PLAN_SELECT = """
    SELECT i.id, i.title, i.domain, i.work_type, i.status, i.due, i.plan_date, i.priority, i.labels,
           i.boss, i.workstream, i.outcome, i.waiting_on, i.chase_date, i.repeat_days, i.plan_time,
           (SELECT p.title FROM items p WHERE p.id = i.parent_id) AS parent_title,
           i.parent_id, (SELECT COUNT(*) FROM items c WHERE c.parent_id = i.id) AS kid_count,
           (SELECT COUNT(*) FROM slips s WHERE s.item_id = i.id) AS slip_count,
           (SELECT s.reason FROM slips s WHERE s.item_id = i.id ORDER BY s.created_at DESC LIMIT 1) AS last_reason
    FROM items i
"""
_PRIO_ORDER = "CASE i.priority WHEN 'P2' THEN 0 WHEN 'P3' THEN 1 WHEN 'P4' THEN 2 ELSE 3 END"


def _plan_row(r):
    d = {k: r[k] for k in r.keys()}
    d["labels"] = parse_labels(d["labels"])
    for k in ("boss", "slip_count", "repeat_days"):
        d[k] = d[k] or 0
    for k in ("workstream", "parent_title", "last_reason", "outcome", "waiting_on", "chase_date", "plan_time"):
        d[k] = d[k] or ""
    return d


def agenda(date):
    """The day plan: what's planned for `date`, what is overdue-by-plan (carried over
    from earlier days; only on today), what's due that day, and a short list of open
    work that could be pulled in."""
    today = datetime.date.today().isoformat()
    conn = get_db()
    planned = conn.execute(
        _PLAN_SELECT + f"WHERE i.plan_date = ? ORDER BY (i.status='done'), i.boss DESC, (COALESCE(i.plan_time,'') = ''), i.plan_time, {_PRIO_ORDER}, i.created_at",
        (date,)).fetchall()
    carried = []
    if date == today:
        carried = conn.execute(
            _PLAN_SELECT + "WHERE i.domain='work' AND i.work_type != 'project' AND i.plan_date != '' AND i.plan_date < ? AND i.status != 'done' "
            f"ORDER BY i.boss DESC, {_PRIO_ORDER}, i.plan_date", (today,)).fetchall()
    pull = conn.execute(
        _PLAN_SELECT + "WHERE i.domain='work' AND i.status NOT IN ('done','waiting','inbox') AND i.work_type != 'project' "
        "AND (i.plan_date IS NULL OR i.plan_date = '' OR i.plan_date > ?) "
        f"ORDER BY i.boss DESC, (i.due != '' AND i.due < ?) DESC, {_PRIO_ORDER}, i.updated_at DESC LIMIT 8",
        (date, today)).fetchall()
    due = conn.execute(
        "SELECT id, title, domain, status FROM items WHERE due = ? AND status != 'done' "
        "AND (plan_date IS NULL OR plan_date = '') ORDER BY domain", (date,)).fetchall()
    _ib = "i.domain='work' AND i.status='inbox' AND i.parent_id = 0 AND COALESCE(i.rec_id,0) = 0 "
    inbox = conn.execute(_PLAN_SELECT + "WHERE " + _ib + "ORDER BY i.created_at DESC LIMIT 6").fetchall()
    inbox_total = conn.execute("SELECT COUNT(*) AS c FROM items i WHERE " + _ib).fetchone()["c"]
    waiting = conn.execute(
        _PLAN_SELECT + "WHERE i.domain='work' AND i.status = 'waiting' AND i.work_type != 'project' "
        "ORDER BY (COALESCE(i.chase_date,'') = ''), i.chase_date, i.updated_at").fetchall()
    conn.close()
    return {
        "waiting": [_plan_row(r) for r in waiting],
        "inbox": [_plan_row(r) for r in inbox],
        "inbox_total": inbox_total,
        "planned": [_plan_row(r) for r in planned],
        "carried": [_plan_row(r) for r in carried],
        "pull": [_plan_row(r) for r in pull],
        "due": [{"id": r["id"], "title": r["title"], "domain": r["domain"],
                 "status": r["status"]} for r in due],
    }


def drop_item(item_id, reason=""):
    """'Won't do': off every list, kept with the reason (and any open steps under it)."""
    it = get_item(item_id)
    if not it:
        return None
    reason = (reason or "").strip()
    note = "Won't do" + (": " + reason if reason else "")
    now = time.time()
    conn = get_db()
    conn.execute(
        "UPDATE items SET status='done', dropped=1, completed_at=COALESCE(completed_at,?), outcome=?, "
        "waiting_on='', chase_date='', updated_at=? WHERE id = ? OR (parent_id = ? AND status != 'done')",
        (now, note, now, item_id, item_id))
    conn.commit()
    conn.close()
    create_entry(item_id, note)
    return get_item(item_id)


def routine_chain(rec_id):
    """A BAU routine can carry steps: they hang under a companion project item that
    is created on first use and linked by rec_id (hidden from the Board)."""
    conn = get_db()
    r = conn.execute("SELECT id FROM items WHERE rec_id = ? LIMIT 1", (rec_id,)).fetchone()
    if r:
        conn.close()
        return get_item(r["id"])
    rec = conn.execute("SELECT title, bau_group FROM recurrences WHERE id = ?", (rec_id,)).fetchone()
    conn.close()
    if not rec:
        return None
    it = create_item({"domain": "work", "work_type": "project", "title": rec["title"],
                      "workstream": rec["bau_group"] or "", "status": "todo"})
    conn = get_db()
    conn.execute("UPDATE items SET rec_id = ? WHERE id = ?", (rec_id, it["id"]))
    conn.commit()
    conn.close()
    return get_item(it["id"])


def push_item(item_id, date, reason=""):
    """Move an item's planned day and keep the reason: a slips row for the metrics,
    plus a normal activity-log entry so it shows in the item's history."""
    it = get_item(item_id)
    if not it or not date:
        return None
    reason = (reason or "").strip()
    old = it.get("plan_date") or ""
    now = time.time()
    conn = get_db()
    conn.execute(
        "INSERT INTO slips (item_id, from_date, to_date, reason, created_at) VALUES (?,?,?,?,?)",
        (item_id, old, date, reason, now))
    conn.execute("UPDATE items SET plan_date = ?, updated_at = ? WHERE id = ?", (date, now, item_id))
    conn.commit()
    conn.close()
    create_entry(item_id, f"Pushed {old or 'from unplanned'} -> {date}" + (f": {reason}" if reason else ""))
    return get_item(item_id)


# ---- workstreams: a managed list, so you pick instead of type ---------------

def list_workstreams():
    conn = get_db()
    rows = conn.execute("SELECT name FROM workstreams ORDER BY name COLLATE NOCASE").fetchall()
    conn.close()
    return [r["name"] for r in rows]


def add_workstream(name):
    """Create a workstream if it doesn't exist (case-insensitively) and return the
    canonical spelling. Empty input returns None."""
    name = (name or "").strip()
    if not name:
        return None
    conn = get_db()
    conn.execute("INSERT OR IGNORE INTO workstreams (name, created_at) VALUES (?,?)", (name, time.time()))
    conn.commit()
    r = conn.execute("SELECT name FROM workstreams WHERE name = ? COLLATE NOCASE", (name,)).fetchone()
    conn.close()
    return r["name"]


def rename_workstream(old, new):
    """Rename everywhere it's used (items and BAU groups). Renaming onto an existing
    workstream merges the two."""
    new = (new or "").strip()
    if not new or not (old or "").strip():
        return list_workstreams()
    conn = get_db()
    o = conn.execute("SELECT id FROM workstreams WHERE name = ? COLLATE NOCASE", (old,)).fetchone()
    t = conn.execute("SELECT id, name FROM workstreams WHERE name = ? COLLATE NOCASE", (new,)).fetchone()
    if t and o and t["id"] != o["id"]:
        new = t["name"]
        conn.execute("DELETE FROM workstreams WHERE id = ?", (o["id"],))
    elif o:
        conn.execute("UPDATE workstreams SET name = ? WHERE id = ?", (new, o["id"]))
    else:
        conn.execute("INSERT OR IGNORE INTO workstreams (name, created_at) VALUES (?,?)", (new, time.time()))
    conn.execute("UPDATE items SET workstream = ? WHERE workstream = ? COLLATE NOCASE", (new, old))
    conn.execute("UPDATE recurrences SET bau_group = ? WHERE bau_group = ? COLLATE NOCASE", (new, old))
    conn.commit()
    conn.close()
    return list_workstreams()


# ---- pickers and attaching an existing item into a chain ---------------------

def _tail_block(parent_id, exclude=0):
    """The most recently added block of a chain (what a new step should follow)."""
    if not parent_id:
        return 0
    conn = get_db()
    r = conn.execute("SELECT MAX(id) AS m FROM items WHERE parent_id = ? AND id != ?",
                     (parent_id, exclude or 0)).fetchone()
    conn.close()
    return r["m"] or 0


def pick_items(q="", kind="item", exclude=0, limit=12):
    """Search for the pickers. kind='chain' lists projects / items that have steps;
    kind='item' lists any work item with its project for context."""
    q = (q or "").strip().lower()
    conn = get_db()
    if kind == "chain":
        rows = conn.execute(
            "SELECT i.id, i.title, i.workstream, '' AS project FROM items i "
            "WHERE i.domain='work' AND i.status != 'done' AND i.parent_id = 0 "
            "AND (i.work_type='project' OR EXISTS (SELECT 1 FROM items c WHERE c.parent_id = i.id)) "
            "ORDER BY i.updated_at DESC").fetchall()
    else:
        rows = conn.execute(
            "SELECT i.id, i.title, i.workstream, "
            "(SELECT p.title FROM items p WHERE p.id = i.parent_id) AS project FROM items i "
            "WHERE i.domain='work' ORDER BY (i.status='done'), i.updated_at DESC").fetchall()
    conn.close()
    out = []
    for r in rows:
        if r["id"] == exclude:
            continue
        hay = " ".join([r["title"] or "", r["workstream"] or "", r["project"] or ""]).lower()
        if not q or q in hay:
            hint = " › ".join(x for x in (r["workstream"], r["project"]) if x)
            out.append({"id": r["id"], "title": r["title"] or "untitled", "hint": hint})
        if len(out) >= limit:
            break
    return out


def attach_to_chain(item_id, project_id, prev_id=None):
    """Make an existing item a step of a chain. It follows `prev_id` if given, otherwise
    the chain's last block."""
    it, pr = get_item(item_id), get_item(project_id)
    if not it or not pr or item_id == project_id or it["domain"] != "work" or pr.get("parent_id"):
        return None
    prev = int(prev_id) if prev_id not in (None, "") else _tail_block(project_id, exclude=item_id)
    ws = it.get("workstream") or pr.get("workstream") or ""
    p, hops = prev, 0
    while p and hops < 1000:          # refuse a loop: the new predecessor can't already follow this item
        if p == item_id:
            return None
        p = (get_item(p) or {}).get("prev_id") or 0
        hops += 1
    conn = get_db()
    conn.execute("UPDATE items SET parent_id = ?, prev_id = ?, workstream = ?, updated_at = ? WHERE id = ?",
                 (project_id, prev, ws, time.time(), item_id))
    conn.commit()
    conn.close()
    create_entry(item_id, f"Added to chain: {pr['title']}")
    return get_item(item_id)


# ---- chains: a project's blocks, the links between them, and the full trace ------

def chain(project_id):
    """Everything the chain view needs: the project, its blocks (subtasks, each pointing
    at the block it follows), directed links between blocks, and a chronological trace
    (adds, log entries, completions) across the whole chain."""
    conn = get_db()
    proj = conn.execute(
        "SELECT id, title, workstream, status FROM items WHERE id = ?", (project_id,)).fetchone()
    if not proj:
        conn.close()
        return None
    rows = conn.execute("""
        SELECT i.id, i.title, i.status, i.work_type, i.prev_id, i.prev_label, i.plan_date, i.priority, i.boss, i.requester,
               i.outcome, i.created_at, i.completed_at, i.notes,
               (SELECT COUNT(*) FROM slips s WHERE s.item_id = i.id) AS slip_count,
               (SELECT s.reason FROM slips s WHERE s.item_id = i.id ORDER BY s.created_at DESC LIMIT 1) AS last_reason,
               (SELECT COUNT(*) FROM entries e WHERE e.item_id = i.id) AS entry_count
        FROM items i WHERE i.parent_id = ? ORDER BY i.id
    """, (project_id,)).fetchall()
    blocks = [dict(r) for r in rows]
    ids = [b["id"] for b in blocks]
    links, trace = [], []
    if ids:
        marks = ",".join("?" * len(ids))
        links = [dict(r) for r in conn.execute(
            f"SELECT id, from_id, to_id, label, note FROM block_links "
            f"WHERE from_id IN ({marks}) AND to_id IN ({marks})", ids + ids).fetchall()]
    titles = {b["id"]: b["title"] for b in blocks}
    titles[project_id] = proj["title"]
    for b in blocks:
        trace.append({"ts": b["created_at"], "kind": "added", "item_id": b["id"],
                      "title": b["title"], "body": ""})
        if b["completed_at"]:
            trace.append({"ts": b["completed_at"], "kind": "done", "item_id": b["id"],
                          "title": b["title"], "body": b["outcome"] or ""})
    marks = ",".join("?" * (len(ids) + 1))
    for e in conn.execute(
            f"SELECT id, item_id, body, created_at, channel, attach_kind, attach_value, attach_label "
            f"FROM entries WHERE item_id IN ({marks})", ids + [project_id]).fetchall():
        trace.append({"ts": e["created_at"], "kind": "log", "entry_id": e["id"], "item_id": e["item_id"],
                      "title": titles.get(e["item_id"], ""), "body": e["body"],
                      "channel": e["channel"] or "", "attach_kind": e["attach_kind"] or "",
                      "attach_value": e["attach_value"] or "", "attach_label": e["attach_label"] or ""})
    files = []
    for a in conn.execute(
            f"SELECT a.*, i.title AS block_title FROM attachments a JOIN items i ON i.id = a.item_id "
            f"WHERE a.item_id IN ({marks}) ORDER BY a.created_at", ids + [project_id]).fetchall():
        f = {k: a[k] for k in ("id", "item_id", "entry_id", "kind", "name", "filename", "value", "mime", "size", "summary",
                                  "created_at")}
        f.update(src="attachment", is_dir=bool(a["is_dir"]), has_file=bool(a["stored"]),
                 block_title=a["block_title"] or "")
        files.append(f)
        if not a["entry_id"]:   # files pinned to a log entry show under that entry instead
            trace.append({"ts": a["created_at"], "kind": "attach", "item_id": a["item_id"],
                          "title": a["block_title"] or "", "body": a["summary"] or "", "file": f})
    by_entry = {}
    for f in files:
        if f["entry_id"]:
            by_entry.setdefault(f["entry_id"], []).append(f)
    for t in trace:
        if t["kind"] == "log":
            t["files"] = by_entry.get(t["entry_id"], [])
    for t in [t for t in trace if t["kind"] == "log" and t.get("attach_value")]:
        files.append({"id": t["entry_id"], "item_id": t["item_id"], "kind": t["attach_kind"] or "url",
                      "name": t["attach_label"] or t["attach_value"], "value": t["attach_value"],
                      "summary": (t["body"] or "")[:160], "created_at": t["ts"], "src": "log",
                      "is_dir": False, "has_file": False, "block_title": t["title"],
                      "channel": t["channel"], "mime": "", "size": 0})
    files.sort(key=lambda f: f["created_at"] or 0)
    external = []
    if ids:
        m2 = ",".join("?" * len(ids))
        for r in conn.execute(
                f"SELECT id, from_id, to_id, label, note FROM block_links "
                f"WHERE (from_id IN ({m2}) AND to_id NOT IN ({m2})) "
                f"OR (to_id IN ({m2}) AND from_id NOT IN ({m2}))", ids * 4).fetchall():
            outgoing = r["from_id"] in ids
            other = r["to_id"] if outgoing else r["from_id"]
            info = conn.execute(
                "SELECT i.title, i.status, i.parent_id, (SELECT p.title FROM items p WHERE p.id = i.parent_id) AS project, "
                "(i.work_type = 'project' OR EXISTS (SELECT 1 FROM items c WHERE c.parent_id = i.id)) AS is_chain "
                "FROM items i WHERE i.id = ?", (other,)).fetchone()
            if info:
                external.append({"id": r["id"], "from_id": r["from_id"], "to_id": r["to_id"],
                                 "label": r["label"], "note": r["note"] or "", "outgoing": outgoing, "other_id": other,
                                 "other_title": info["title"], "other_project": info["project"] or "",
                                 "other_status": info["status"], "other_parent": info["parent_id"] or 0,
                                 "other_is_chain": bool(info["is_chain"])})
    conn.close()
    trace.sort(key=lambda t: t["ts"] or 0)
    return {"project": dict(proj), "blocks": blocks, "links": links, "trace": trace,
            "external_links": external, "files": files, "project_links": item_links(project_id),
            "linked_chains": chain_links_map().get(project_id, [])}


def item_links(item_id):
    """Every connection of one task, in either direction, with enough about the other end to jump to it."""
    conn = get_db()
    out = []
    for r in conn.execute("SELECT id, from_id, to_id, label, note FROM block_links "
                          "WHERE from_id = ? OR to_id = ? ORDER BY created_at", (item_id, item_id)).fetchall():
        outgoing = r["from_id"] == item_id
        other = r["to_id"] if outgoing else r["from_id"]
        info = conn.execute(
            "SELECT i.title, i.status, i.parent_id, i.work_type, "
            "(SELECT p.title FROM items p WHERE p.id = i.parent_id) AS project, "
            "(SELECT COUNT(*) FROM items c WHERE c.parent_id = i.id) AS kids FROM items i WHERE i.id = ?",
            (other,)).fetchone()
        if not info:
            continue
        out.append({"id": r["id"], "label": r["label"], "note": r["note"] or "", "outgoing": outgoing,
                    "other_id": other, "other_title": info["title"], "other_status": info["status"],
                    "other_project": info["project"] or "", "other_parent": info["parent_id"] or 0,
                    "other_is_chain": bool(info["work_type"] == "project" or info["kids"])})
    conn.close()
    return out


def chain_links_map():
    """For every chain (top-level item), the other chains it is connected to by any link, in either direction."""
    conn = get_db()
    top = {}
    for r in conn.execute("SELECT id, parent_id, title FROM items").fetchall():
        top[r["id"]] = (r["parent_id"] or r["id"], r["title"])
    titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM items WHERE parent_id = 0").fetchall()}
    out = {}
    for r in conn.execute("SELECT from_id, to_id FROM block_links").fetchall():
        a, b = top.get(r["from_id"]), top.get(r["to_id"])
        if not a or not b or a[0] == b[0]:
            continue
        for x, y in ((a[0], b[0]), (b[0], a[0])):
            lst = out.setdefault(x, [])
            if not any(e["id"] == y for e in lst):
                lst.append({"id": y, "title": titles.get(y, "")})
    conn.close()
    return out


def create_block_link(from_id, to_id, label="", note=""):
    try:
        a, b = int(from_id), int(to_id)
    except (ValueError, TypeError):
        return {"ok": False}
    if a == b:
        return {"ok": False}
    conn = get_db()
    ex = conn.execute("SELECT id FROM block_links WHERE from_id = ? AND to_id = ?", (a, b)).fetchone()
    if not ex:
        conn.execute("INSERT INTO block_links (from_id, to_id, label, note, created_at) VALUES (?,?,?,?,?)",
                     (a, b, (label or "").strip(), (note or "").strip(), time.time()))
        conn.commit()
        conn.close()
        # leave a trail on both ends so the reason is visible in each item's history
        fa, fb = get_item(a), get_item(b)
        if fa and fb:
            lab = (label or "").strip() or "related"
            why = (" — " + note.strip()) if (note or "").strip() else ""
            create_entry(a, f"Linked: {lab} → {fb['title']}{why}")
            create_entry(b, f"Linked: {fa['title']} {lab} this{why}")
        return {"ok": True}
    conn.close()
    return {"ok": True}


def update_block_link(link_id, data):
    """Edit a dependency link: its label, or either end (swap direction = swap the ends)."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM block_links WHERE id = ?", (link_id,)).fetchone()
    if not cur:
        conn.close()
        return {"ok": False}
    try:
        a, b = int(data.get("from_id", cur["from_id"])), int(data.get("to_id", cur["to_id"]))
    except (ValueError, TypeError):
        conn.close()
        return {"ok": False}
    label = ((data["label"] if "label" in data else cur["label"]) or "").strip()
    if "note" in data:
        conn.execute("UPDATE block_links SET note = ? WHERE id = ?", ((data["note"] or "").strip(), link_id))
    if a == b:
        conn.close()
        return {"ok": False}
    dup = conn.execute("SELECT id FROM block_links WHERE from_id = ? AND to_id = ? AND id != ?",
                       (a, b, link_id)).fetchone()
    if dup:   # the same link already exists: keep one, with the new label
        conn.execute("DELETE FROM block_links WHERE id = ?", (link_id,))
        conn.execute("UPDATE block_links SET label = ? WHERE id = ?", (label, dup["id"]))
    else:
        conn.execute("UPDATE block_links SET from_id = ?, to_id = ?, label = ? WHERE id = ?", (a, b, label, link_id))
    conn.commit()
    conn.close()
    return {"ok": True}


def delete_block_link(link_id):
    conn = get_db()
    conn.execute("DELETE FROM block_links WHERE id = ?", (link_id,))
    conn.commit()
    conn.close()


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