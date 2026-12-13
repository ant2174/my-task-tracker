"""
HTTP layer. A tiny stdlib request handler that maps URLs onto the backend
functions. No framework, no dependencies.
"""

import re
import json
import http.server
import socketserver
import datetime
from urllib.parse import urlparse, parse_qs

import core
import bau
import reporting
import questions
from ui_html import PAGE


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    # ---- response helpers ---------------------------------------------------

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _html(self, html):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _csv(self, text, filename):
        body = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            return {}

    def _q(self, p, key, default):
        return parse_qs(p.query).get(key, [default])[0]

    # ---- GET ----------------------------------------------------------------

    def do_GET(self):
        p = urlparse(self.path)

        if p.path == "/":
            return self._html(PAGE)
        if p.path == "/api/items":
            return self._json(core.list_items(self._q(p, "domain", "work")))
        if p.path == "/api/labels":
            return self._json(core.distinct_labels(self._q(p, "domain", "work")))
        if p.path == "/api/requesters":
            return self._json(core.distinct_requesters())
        if p.path == "/api/resources":
            return self._json(core.list_resources(self._q(p, "domain", "work")))
        if p.path == "/api/bau":
            return self._json(bau.list_bau())
        if p.path == "/api/bookmarks":
            return self._json(core.list_bookmarks())
        m = re.match(r"^/api/bau/(\d+)$", p.path)
        if m:
            d = bau.get_bau(int(m.group(1)))
            return self._json(d) if d else self._json({"error": "not found"}, 404)
        m = re.match(r"^/api/bau/(\d+)/entries$", p.path)
        if m:
            return self._json(bau.list_bau_entries(int(m.group(1))))
        m = re.match(r"^/api/bau/(\d+)/links$", p.path)
        if m:
            return self._json(bau.list_bau_links(int(m.group(1))))
        if p.path == "/api/timeline":
            return self._json(reporting.timeline(
                self._q(p, "range", "week"),
                self._q(p, "type", "all"),
                self._q(p, "requester", "all"),
            ))
        if p.path == "/api/stats":
            return self._json(reporting.work_stats())
        if p.path == "/api/search_items":
            return self._json(core.search_items(self._q(p, "q", "")))
        if p.path == "/api/agenda":
            return self._json(core.agenda(self._q(p, "date", datetime.date.today().isoformat())))

        m = re.match(r"^/api/connections/(\d+)$", p.path)
        if m:
            return self._json(core.list_connections(int(m.group(1))))
        m = re.match(r"^/api/items/(\d+)/entries$", p.path)
        if m:
            return self._json(core.list_entries(int(m.group(1))))
        m = re.match(r"^/api/items/(\d+)/links$", p.path)
        if m:
            return self._json(core.list_links(int(m.group(1))))

        if p.path == "/api/export":
            domain = self._q(p, "domain", "work")
            return self._csv(reporting.export_csv(domain), f"tracker-{domain}.csv")
        if p.path == "/api/export_bau":
            return self._csv(reporting.export_bau(), "tracker-bau.csv")
        if p.path == "/api/export_questions":
            return self._csv(reporting.export_questions(), "tracker-questions.csv")
        if p.path == "/api/questions":
            return self._json(questions.list_questions())

        self._json({"error": "not found"}, 404)

    # ---- POST ---------------------------------------------------------------

    def do_POST(self):
        p = urlparse(self.path)

        m = re.match(r"^/api/items/(\d+)/(start|stop)$", p.path)
        if m:
            i, a = int(m.group(1)), m.group(2)
            return self._json(core.timer_start(i) if a == "start" else core.timer_stop(i))
        m = re.match(r"^/api/items/(\d+)/duplicate$", p.path)
        if m:
            return self._json(core.duplicate_item(int(m.group(1))), 201)
        m = re.match(r"^/api/items/(\d+)/promote$", p.path)
        if m:
            return self._json(core.promote_to_work(int(m.group(1))), 201)
        m = re.match(r"^/api/items/(\d+)/entries$", p.path)
        if m:
            b = self._body()
            return self._json(core.create_entry(
                int(m.group(1)), b.get("body", ""),
                b.get("attach_kind", ""), b.get("attach_value", ""), b.get("attach_label", "")))
        m = re.match(r"^/api/items/(\d+)/links$", p.path)
        if m:
            b = self._body()
            return self._json(core.create_link(
                int(m.group(1)), b.get("label", ""), b.get("kind", "url"),
                b.get("value", ""), b.get("note", "")))
        m = re.match(r"^/api/bau/(\d+)/tick$", p.path)
        if m:
            return self._json(bau.tick_bau(int(m.group(1)), self._body().get("done")))
        m = re.match(r"^/api/bau/(\d+)/plan$", p.path)
        if m:
            return self._json(bau.set_bau_plan(int(m.group(1)), self._body().get("date", "")))
        m = re.match(r"^/api/bau/(\d+)/entries$", p.path)
        if m:
            b = self._body()
            return self._json(bau.create_bau_entry(
                int(m.group(1)), b.get("body", ""), b.get("attach_kind", ""),
                b.get("attach_value", ""), b.get("attach_label", ""), b.get("period_key")))
        m = re.match(r"^/api/bau/(\d+)/links$", p.path)
        if m:
            b = self._body()
            return self._json(bau.create_bau_link(
                int(m.group(1)), b.get("label", ""), b.get("kind", "url"),
                b.get("value", ""), b.get("note", "")))

        m = re.match(r"^/api/questions/(\d+)/check$", p.path)
        if m:
            b = self._body()
            return self._json(questions.check_in(
                int(m.group(1)), b.get("outcome", ""), b.get("answer", ""),
                b.get("answered_by", ""), b.get("days", questions.ASKED_CHECK_DAYS)))
        if p.path == "/api/questions":
            r = questions.create_question(self._body())
            return self._json(r, 400 if "error" in r else 201)
        if p.path == "/api/items":
            return self._json(core.create_item(self._body()), 201)
        if p.path == "/api/bau":
            return self._json(bau.create_recurrence(self._body()), 201)
        if p.path == "/api/bookmarks":
            return self._json(core.create_bookmark(self._body()), 201)
        if p.path == "/api/connections":
            b = self._body()
            return self._json(core.create_connection(b.get("a"), b.get("b"), b.get("label", "")), 201)
        if p.path == "/api/open":
            ok, msg = core.open_local(self._body().get("value", ""))
            return self._json({"ok": ok, "message": msg}, 200 if ok else 400)
        if p.path == "/api/backup":
            f = reporting.make_backup()
            import os
            return self._json({"ok": bool(f), "file": os.path.basename(f) if f else None})

        self._json({"error": "not found"}, 404)

    # ---- PUT ----------------------------------------------------------------

    def do_PUT(self):
        p = urlparse(self.path)
        m = re.match(r"^/api/items/(\d+)$", p.path)
        if m:
            return self._json(core.update_item(int(m.group(1)), self._body()))
        m = re.match(r"^/api/bau/(\d+)$", p.path)
        if m:
            return self._json(bau.update_bau(int(m.group(1)), self._body()))
        m = re.match(r"^/api/bookmarks/(\d+)$", p.path)
        if m:
            return self._json(core.update_bookmark(int(m.group(1)), self._body()))
        m = re.match(r"^/api/questions/(\d+)$", p.path)
        if m:
            return self._json(questions.update_question(int(m.group(1)), self._body()))
        m = re.match(r"^/api/entries/(\d+)$", p.path)
        if m:
            core.update_entry(int(m.group(1)), self._body().get("body", ""))
            return self._json({"ok": True})
        m = re.match(r"^/api/bau_entries/(\d+)$", p.path)
        if m:
            bau.update_bau_entry(int(m.group(1)), self._body().get("body", ""))
            return self._json({"ok": True})
        m = re.match(r"^/api/connections/(\d+)$", p.path)
        if m:
            core.update_connection(int(m.group(1)), self._body().get("label", ""))
            return self._json({"ok": True})
        self._json({"error": "not found"}, 404)

    # ---- DELETE -------------------------------------------------------------

    def do_DELETE(self):
        p = urlparse(self.path)
        m = re.match(r"^/api/items/(\d+)$", p.path)
        if m:
            core.delete_item(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/entries/(\d+)$", p.path)
        if m:
            core.delete_entry(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/links/(\d+)$", p.path)
        if m:
            core.delete_link(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/bau_entries/(\d+)$", p.path)
        if m:
            bau.delete_bau_entry(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/bau_links/(\d+)$", p.path)
        if m:
            bau.delete_bau_link(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/bau/(\d+)$", p.path)
        if m:
            return self._json(bau.delete_recurrence(int(m.group(1))))
        m = re.match(r"^/api/bookmarks/(\d+)$", p.path)
        if m:
            return self._json(core.delete_bookmark(int(m.group(1))))
        m = re.match(r"^/api/questions/(\d+)$", p.path)
        if m:
            questions.delete_question(int(m.group(1)))
            return self._json({"ok": True})
        m = re.match(r"^/api/connections/(\d+)$", p.path)
        if m:
            core.delete_connection(int(m.group(1)))
            return self._json({"ok": True})
        self._json({"error": "not found"}, 404)


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True