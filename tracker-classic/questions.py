"""
Questions: things you want answered, who to ask, and a check-in loop that keeps
resurfacing each one until it is answered (or dropped). The answer is stored
with the question so it can be found later.

Lifecycle:  open  ->  asked  ->  answered   (or dropped at any point)
Every unanswered question has a next_check date. When that date arrives it shows
up as a check-in; "still waiting" pushes it out again and counts the nudge.
"""

import time
import datetime

from db import get_db

OPEN_STATES = ("open", "asked")
FIRST_CHECK_DAYS = 2   # new question: nudge to go and ask
ASKED_CHECK_DAYS = 3   # after asking: nudge to see if there's an answer

EDITABLE = {"question", "topic", "ask_who", "what_to_ask", "answer", "answered_by", "next_check"}


def _shift(days):
    return (datetime.date.today() + datetime.timedelta(days=days)).isoformat()


def _row(r):
    d = dict(r)
    d["check_due"] = False
    d["check_in_days"] = None
    if d["status"] in OPEN_STATES and d.get("next_check"):
        try:
            left = (datetime.date.fromisoformat(d["next_check"]) - datetime.date.today()).days
            d["check_in_days"] = left
            d["check_due"] = left <= 0
        except ValueError:
            pass
    return d


def list_questions():
    conn = get_db()
    rows = conn.execute("SELECT * FROM questions ORDER BY created_at DESC").fetchall()
    conn.close()
    return [_row(r) for r in rows]


def get_question(qid):
    conn = get_db()
    r = conn.execute("SELECT * FROM questions WHERE id = ?", (qid,)).fetchone()
    conn.close()
    return _row(r) if r else None


def create_question(data):
    text = (data.get("question") or "").strip()
    if not text:
        return {"error": "question is required"}
    now = time.time()
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO questions (question, topic, ask_who, what_to_ask, status, next_check, "
        "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
        (text, (data.get("topic") or "").strip(), (data.get("ask_who") or "").strip(),
         (data.get("what_to_ask") or "").strip(), "open", _shift(FIRST_CHECK_DAYS), now, now),
    )
    conn.commit()
    qid = cur.lastrowid
    conn.close()
    return get_question(qid)


def update_question(qid, data):
    fields, values = [], []
    for k, v in data.items():
        if k in EDITABLE:
            fields.append(f"{k} = ?")
            values.append(v if v is not None else "")
    if fields:
        fields.append("updated_at = ?")
        values += [time.time(), qid]
        conn = get_db()
        conn.execute(f"UPDATE questions SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()
    return get_question(qid)


def delete_question(qid):
    conn = get_db()
    conn.execute("DELETE FROM questions WHERE id = ?", (qid,))
    conn.commit()
    conn.close()


def check_in(qid, outcome, answer="", answered_by="", days=ASKED_CHECK_DAYS):
    """Record the result of a check-in. outcome: asked | waiting | answered | dropped | reopen."""
    q = get_question(qid)
    if not q:
        return None
    now = time.time()
    try:
        days = max(1, int(days))
    except (ValueError, TypeError):
        days = ASKED_CHECK_DAYS
    conn = get_db()
    if outcome == "asked":
        conn.execute("UPDATE questions SET status='asked', asked_at=COALESCE(asked_at, ?), "
                     "next_check=?, updated_at=? WHERE id=?", (now, _shift(days), now, qid))
    elif outcome == "waiting":
        conn.execute("UPDATE questions SET status='asked', asked_at=COALESCE(asked_at, ?), "
                     "check_count=check_count+1, last_checked=?, next_check=?, updated_at=? "
                     "WHERE id=?", (now, now, _shift(days), now, qid))
    elif outcome == "answered":
        conn.execute("UPDATE questions SET status='answered', answer=?, answered_by=?, "
                     "answered_at=?, last_checked=?, next_check='', updated_at=? WHERE id=?",
                     ((answer or "").strip(), (answered_by or "").strip(), now, now, now, qid))
    elif outcome == "dropped":
        conn.execute("UPDATE questions SET status='dropped', next_check='', updated_at=? WHERE id=?",
                     (now, qid))
    elif outcome == "reopen":
        conn.execute("UPDATE questions SET status='open', next_check=?, updated_at=? WHERE id=?",
                     (_shift(FIRST_CHECK_DAYS), now, qid))
    conn.commit()
    conn.close()
    return get_question(qid)
