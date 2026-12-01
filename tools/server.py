#!/usr/bin/env python3
"""Local web UI for the Neovim practice course. Standard library only.

    python3 tools/server.py [port]        then open http://localhost:8765

PROGRESS.txt is the single source of truth for what is done, so ticking a
day in Neovim or in the browser has the same effect.
"""

import datetime
import json
import pathlib
import re
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import drill

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROGRESS = ROOT / "PROGRESS.txt"
META = ROOT / ".practice-meta.json"
TAG = "lessons"
LINE = re.compile(r"^(\s*)\[([ xX])\](\s+Day\s+(\d+)\s+)(\S+)\s*$")
WEEK = re.compile(r"^WEEK\s+(\d+)\s+(.*\S)\s*$")


PROPER = {"lazyvim": "LazyVim", "neovim": "Neovim", "claude": "Claude", "code": "Code", "ide": "IDE",
          "vim": "Vim", "git": "Git", "tmux": "tmux", "lazygit": "lazygit", "vs": "VS"}


def nice(text):
    """Sentence case that keeps product names right: 'LAZYVIM AS YOUR IDE' -> 'LazyVim as your IDE'."""
    words = [PROPER.get(w.strip(",:+").lower(), w.lower()) for w in text.split()]
    out = " ".join(words)
    return out[:1].upper() + out[1:] if out[:1].islower() and words[0] not in ("tmux", "lazygit") else out


def git(*args):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, text=True
    )


def original(path):
    """Lesson text as first written (from the git tag), else the working file."""
    res = git("show", f"{TAG}:{path}")
    return res.stdout if res.returncode == 0 else (ROOT / path).read_text()


def read_lessons():
    lessons, week, week_title = [], 0, ""
    for raw in PROGRESS.read_text().splitlines():
        w = WEEK.match(raw)
        if w:
            week, week_title = int(w.group(1)), nice(w.group(2))
            continue
        m = LINE.match(raw)
        if not m:
            continue
        path = m.group(5)
        text = original(path) if (ROOT / path).exists() else ""
        head = text.splitlines()[:6]
        title = (
            nice(re.sub(r"^DAY\s+\d+\s*-\s*", "", head[0]).strip())
            if head
            else path
        )
        goal = next(
            (
                re.sub(r"\s{2,}Time:.*$", "", h[5:]).strip()
                for h in head
                if h.startswith("Goal:")
            ),
            "",
        )
        minutes = next(
            (
                m2.group(1)
                for h in head
                for m2 in [re.search(r"Time:\s*([\d-]+)", h)]
                if m2
            ),
            "20",
        )
        lessons.append(
            {
                "day": int(m.group(4)),
                "week": week,
                "weekTitle": week_title,
                "path": path,
                "title": title,
                "goal": goal[:1].upper() + goal[1:],
                "minutes": minutes,
                "done": m.group(2).lower() == "x",
            }
        )
    return lessons


def load_meta():
    try:
        return json.loads(META.read_text())
    except (OSError, ValueError):
        return {"completed": {}, "active": []}


def state():
    lessons = read_lessons()
    meta = load_meta()
    today = datetime.date.today().isoformat()
    changed = set(git("diff", "--name-only", TAG, "--").stdout.split())
    completed = meta.setdefault("completed", {})
    active = set(meta.setdefault("active", []))
    for lesson in lessons:
        key = str(lesson["day"])
        if lesson["done"] and key not in completed:
            completed[key] = today
            active.add(today)
        if not lesson["done"]:
            completed.pop(key, None)
        lesson["doneOn"] = completed.get(key)
        lesson["started"] = lesson["path"] in changed
    drills = (
        sorted((p.name for p in drill.DRILLS.glob("*.txt")), reverse=True)
        if drill.DRILLS.exists()
        else []
    )
    active.update(name[:10] for name in drills)
    meta["active"] = sorted(active)
    META.write_text(json.dumps(meta, indent=2))

    streak, day = 0, datetime.date.today()
    if day.isoformat() not in active:
        day -= datetime.timedelta(days=1)
    while day.isoformat() in active:
        streak += 1
        day -= datetime.timedelta(days=1)
    return {
        "lessons": lessons,
        "today": today,
        "streak": streak,
        "activeDays": meta["active"],
        "drills": drills,
        "practicedToday": today in active,
        "root": str(ROOT).replace(str(pathlib.Path.home()), "~"),
    }


def set_done(day, done):
    lines = PROGRESS.read_text().splitlines(keepends=True)
    for i, raw in enumerate(lines):
        m = LINE.match(raw.rstrip("\n"))
        if m and int(m.group(4)) == day:
            lines[i] = f"{m.group(1)}[{'x' if done else ' '}]{m.group(3)}{m.group(5)}\n"
            PROGRESS.write_text("".join(lines))
            return True
    return False


def lesson_by_day(day):
    return next((x for x in read_lessons() if x["day"] == day), None)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, ctype="application/json", status=200):
        data = (
            body
            if isinstance(body, bytes)
            else (body if isinstance(body, str) else json.dumps(body)).encode()
        )
        self.send_response(status)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def query(self):
        _, _, qs = self.path.partition("?")
        return dict(p.split("=", 1) for p in qs.split("&") if "=" in p)

    def do_GET(self):
        route = self.path.split("?")[0]
        q = self.query()
        if route == "/":
            return self.send((ROOT / "tools" / "ui.html").read_bytes(), "text/html")
        if route == "/api/state":
            return self.send(state())
        if route == "/api/lesson":
            lesson = lesson_by_day(int(q.get("day", 0)))
            if not lesson:
                return self.send({"error": "unknown lesson"}, status=404)
            return self.send(
                {
                    "original": original(lesson["path"]),
                    "mine": (ROOT / lesson["path"]).read_text(),
                }
            )
        if route == "/api/cheatsheet":
            return self.send({"text": (ROOT / "CHEATSHEET.txt").read_text()})
        if route == "/api/drill":
            name = q.get("name", "")
            if (
                not re.fullmatch(r"\d{4}-\d\d-\d\d(-\d+)?\.txt", name)
                or not (drill.DRILLS / name).exists()
            ):
                return self.send({"error": "unknown drill"}, status=404)
            return self.send({"name": name, "text": (drill.DRILLS / name).read_text()})
        self.send({"error": "not found"}, status=404)

    def do_POST(self):
        # The custom header blocks cross-site form posts from other web pages.
        if self.headers.get("X-Practice") != "1":
            return self.send({"error": "forbidden"}, status=403)
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        route = self.path.split("?")[0]
        if route == "/api/toggle":
            ok = set_done(int(body["day"]), bool(body["done"]))
            return self.send(
                state() if ok else {"error": "unknown lesson"},
                status=200 if ok else 404,
            )
        if route == "/api/reset":
            lesson = lesson_by_day(int(body["day"]))
            if not lesson:
                return self.send({"error": "unknown lesson"}, status=404)
            res = git("checkout", TAG, "--", lesson["path"])
            git("reset", "-q", "--", lesson["path"])
            if res.returncode != 0:
                return self.send({"error": res.stderr.strip()}, status=500)
            return self.send(state())
        if route == "/api/drill":
            path = drill.create(new=bool(body.get("new")))
            return self.send(
                {"name": path.name, "text": path.read_text(), "state": state()}
            )
        self.send({"error": "not found"}, status=404)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        sys.exit(
            f"Port {port} is already in use. The UI may already be running: http://localhost:{port}\n"
            f"Or pick another port:  ./practice ui {port + 1}"
        )
    print(f"Neovim practice UI:  http://localhost:{port}\nPress Ctrl-C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
