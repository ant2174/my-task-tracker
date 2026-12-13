"""
Attachments: files, folders, links and pasted screenshots attached to a task, a chain
step or a project.

Two storage modes:
  * uploads (pasted screenshots, dropped files) are copied into ./attachments/ under a
    content-hash name, so the same image is stored once and survives the original moving;
  * paths and links are only recorded (a folder or a big file stays where it is and opens
    with the system's default app).
Each attachment carries a short summary so it can be recognised later.
"""

import os
import re
import time
import base64
import hashlib
import mimetypes

from db import get_db, get_meta, set_meta, ATTACH_DIR

MAX_UPLOAD = 30 * 1024 * 1024
IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}
INLINE_TYPES = IMAGE_TYPES | {"application/pdf"}


def _row(r):
    d = dict(r)
    d["is_dir"] = bool(d.get("is_dir"))
    d["has_file"] = bool(d.get("stored"))
    d.pop("stored", None)
    return d


def list_attachments(item_id):
    conn = get_db()
    rows = conn.execute("SELECT * FROM attachments WHERE item_id = ? ORDER BY created_at", (item_id,)).fetchall()
    conn.close()
    return [_row(r) for r in rows]


def get_attachment(aid):
    conn = get_db()
    r = conn.execute("SELECT * FROM attachments WHERE id = ?", (aid,)).fetchone()
    conn.close()
    return dict(r) if r else None


def add_attachment(item_id, data):
    """Create an attachment from an upload ({data: base64, name, mime}) or from a
    path / link ({value}). Returns the new row, or {"error": ...}."""
    now = time.time()
    summary = (data.get("summary") or "").strip()
    entry_id = int(data.get("entry_id") or 0)
    stored, mime, size, is_dir = "", "", 0, 0
    if data.get("data"):
        try:
            raw = base64.b64decode(data["data"], validate=False)
        except Exception:
            return {"error": "Couldn't read that file."}
        if len(raw) > MAX_UPLOAD:
            return {"error": "That file is over 30 MB. Attach it by path instead."}
        name = (data.get("name") or "attachment").strip() or "attachment"
        mime = (data.get("mime") or mimetypes.guess_type(name)[0] or "application/octet-stream").lower()
        kind = "image" if mime in IMAGE_TYPES else "upload"
        ext = os.path.splitext(name)[1].lower()
        if not re.fullmatch(r"\.[a-z0-9]{1,8}", ext):
            ext = mimetypes.guess_extension(mime) or ""
        stored = hashlib.sha256(raw).hexdigest()[:40] + ext
        os.makedirs(ATTACH_DIR, exist_ok=True)
        path = os.path.join(ATTACH_DIR, stored)
        if not os.path.exists(path):
            with open(path, "wb") as f:
                f.write(raw)
        size, value = len(raw), ""
    else:
        value = (data.get("value") or "").strip().strip("'\"")
        if not value:
            return {"error": "Nothing to attach."}
        if re.match(r"^https?://", value, re.I):
            kind, name = "url", data.get("name") or value
        elif re.match(r"^obsidian://", value, re.I):
            kind, name = "obsidian", data.get("name") or value
        else:
            value = os.path.expanduser(value)
            if not os.path.exists(value):
                return {"error": "Not found on this machine: " + value}
            kind, is_dir = "local", 1 if os.path.isdir(value) else 0
            name = data.get("name") or os.path.basename(value.rstrip("/")) or value
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO attachments (item_id, entry_id, kind, name, filename, value, stored, mime, size, is_dir, "
        "summary, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (item_id, entry_id, kind, name, name, value, stored, mime, size, is_dir, summary, now))
    conn.execute("UPDATE items SET updated_at = ? WHERE id = ?", (now, item_id))
    conn.commit()
    aid = cur.lastrowid
    conn.close()
    return _row(_fetch(aid))


def _fetch(aid):
    conn = get_db()
    r = conn.execute("SELECT * FROM attachments WHERE id = ?", (aid,)).fetchone()
    conn.close()
    return r


def update_attachment(aid, data):
    fields, vals = [], []
    for k in ("summary", "name"):
        if k in data:
            v = (data[k] or "").strip()
            if k == "name" and not v:       # blank name = back to the original file name
                fields.append("name = filename")
                continue
            fields.append(f"{k} = ?")
            vals.append(v)
    if fields:
        vals.append(aid)
        conn = get_db()
        conn.execute(f"UPDATE attachments SET {', '.join(fields)} WHERE id = ?", vals)
        conn.commit()
        conn.close()
    r = _fetch(aid)
    return _row(r) if r else None


def _remove_if_unused(stored):
    if not stored:
        return
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) AS c FROM attachments WHERE stored = ?", (stored,)).fetchone()["c"]
    conn.close()
    if n == 0:
        try:
            os.remove(os.path.join(ATTACH_DIR, os.path.basename(stored)))
        except OSError:
            pass


def delete_attachment(aid):
    r = get_attachment(aid)
    if not r:
        return
    conn = get_db()
    conn.execute("DELETE FROM attachments WHERE id = ?", (aid,))
    conn.commit()
    conn.close()
    _remove_if_unused(r["stored"])


def delete_for_item(item_id):
    conn = get_db()
    stored = [r["stored"] for r in conn.execute(
        "SELECT stored FROM attachments WHERE item_id = ? AND stored != ''", (item_id,)).fetchall()]
    conn.execute("DELETE FROM attachments WHERE item_id = ?", (item_id,))
    conn.commit()
    conn.close()
    for s in set(stored):
        _remove_if_unused(s)


def file_info(aid):
    """(path, mime, name, inline) for an uploaded attachment, or None."""
    r = get_attachment(aid)
    if not r or not r["stored"]:
        return None
    path = os.path.join(ATTACH_DIR, os.path.basename(r["stored"]))
    if not os.path.exists(path):
        return None
    mime = (r["mime"] or mimetypes.guess_type(r["name"])[0] or "application/octet-stream").lower()
    return path, mime, r["filename"] or r["name"], mime in INLINE_TYPES


def migrate_links():
    """One-time: fold the older per-task `links` rows into attachments so there is a
    single place for files and links."""
    if get_meta("links_migrated") == "1":
        return
    conn = get_db()
    rows = conn.execute("SELECT * FROM links ORDER BY created_at").fetchall()
    for r in rows:
        kind = r["kind"] if r["kind"] in ("url", "local", "obsidian", "excel") else "url"
        is_dir = 1 if kind == "local" and os.path.isdir(os.path.expanduser(r["value"] or "")) else 0
        conn.execute(
            "INSERT INTO attachments (item_id, kind, name, value, stored, mime, size, is_dir, summary, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (r["item_id"], kind, (r["label"] or r["note"] or r["value"] or "").strip(), r["value"], "", "", 0,
             is_dir, (r["note"] or "").strip(), r["created_at"]))
    conn.commit()
    conn.close()
    set_meta("links_migrated", "1")
