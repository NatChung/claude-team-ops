#!/usr/bin/env python3
"""
Pre-retro JSONL stats — count user/assistant messages per session,
attribute to the day the session started (TW timezone),
print per-session and per-day aggregates.

Usage:
    scripts/pre-retro-stats.py [since YYYY-MM-DD]

Without `since`, prints all sessions. With `since`, filters to sessions
whose first message timestamp is on or after that date (TW).

Reads .jsonl from ~/.claude/projects/<encoded-repo-path>/
(override with PROJECT_DIR env var).
"""

import json
import os
import sys
import subprocess
from collections import defaultdict
from datetime import datetime, timezone, timedelta

TW = timezone(timedelta(hours=8))


def project_dir():
    if os.environ.get("PROJECT_DIR"):
        return os.environ["PROJECT_DIR"]
    repo = subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).strip()
    encoded = repo.replace("/", "-")
    return os.path.expanduser(f"~/.claude/projects/{encoded}")


def parse_iso(ts):
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def is_real_user_msg(d):
    """User message that is actual user text, not tool_result / system."""
    if d.get("type") != "user":
        return False
    msg = d.get("message", {})
    content = msg.get("content")
    if isinstance(content, str):
        return True
    if isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                return True
    return False


def is_assistant_msg(d):
    return d.get("type") == "assistant"


def session_stats(path):
    first_ts = None
    last_ts = None
    user = 0
    assistant = 0
    first_user_text = ""
    with open(path, errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except Exception:
                continue
            ts = d.get("timestamp")
            if ts:
                if first_ts is None:
                    first_ts = ts
                last_ts = ts
            if is_real_user_msg(d):
                user += 1
                if not first_user_text:
                    msg = d["message"]["content"]
                    if isinstance(msg, str):
                        first_user_text = msg
                    elif isinstance(msg, list):
                        for c in msg:
                            if isinstance(c, dict) and c.get("type") == "text":
                                first_user_text = c.get("text", "")
                                break
            elif is_assistant_msg(d):
                assistant += 1
    return {
        "first_ts": first_ts,
        "last_ts": last_ts,
        "user": user,
        "assistant": assistant,
        "total": user + assistant,
        "first_user_text": first_user_text.replace("\n", " ")[:80],
    }


def main():
    since = None
    if len(sys.argv) > 1:
        since = datetime.strptime(sys.argv[1], "%Y-%m-%d").date()

    pdir = project_dir()
    if not os.path.isdir(pdir):
        print(f"Error: project dir not found: {pdir}", file=sys.stderr)
        sys.exit(1)

    sessions = []
    for name in sorted(os.listdir(pdir)):
        if not name.endswith(".jsonl"):
            continue
        s = session_stats(os.path.join(pdir, name))
        s["file"] = name
        sessions.append(s)

    # filter by since (TW date of first_ts)
    if since:
        kept = []
        for s in sessions:
            if not s["first_ts"]:
                continue
            tw_day = parse_iso(s["first_ts"]).astimezone(TW).date()
            if tw_day >= since:
                kept.append(s)
        sessions = kept

    # per session, sorted by first_ts
    sessions_dated = [s for s in sessions if s["first_ts"]]
    sessions_dated.sort(key=lambda s: s["first_ts"])

    print(f"# Sessions ({len(sessions_dated)} with timestamp, "
          f"{len(sessions) - len(sessions_dated)} undated)\n")
    print(f"{'TW start':<20} {'user':>5} {'asst':>5} {'total':>6}  topic / file")
    print("-" * 100)
    for s in sessions_dated:
        tw = parse_iso(s["first_ts"]).astimezone(TW)
        print(f"{tw.strftime('%Y-%m-%d %H:%M'):<20} "
              f"{s['user']:>5} {s['assistant']:>5} {s['total']:>6}  "
              f"{s['first_user_text'] or '(no user text)'} | {s['file'][:8]}")

    # aggregate by TW start day
    by_day = defaultdict(lambda: {"sessions": 0, "user": 0, "assistant": 0, "total": 0})
    for s in sessions_dated:
        day = parse_iso(s["first_ts"]).astimezone(TW).date().isoformat()
        by_day[day]["sessions"] += 1
        by_day[day]["user"] += s["user"]
        by_day[day]["assistant"] += s["assistant"]
        by_day[day]["total"] += s["total"]

    print(f"\n# By TW start day\n")
    print(f"{'Day':<12} {'sessions':>9} {'user':>6} {'asst':>6} {'total':>7}")
    print("-" * 50)
    for day in sorted(by_day):
        d = by_day[day]
        print(f"{day:<12} {d['sessions']:>9} {d['user']:>6} {d['assistant']:>6} {d['total']:>7}")

    # totals
    tot_s = sum(d["sessions"] for d in by_day.values())
    tot_u = sum(d["user"] for d in by_day.values())
    tot_a = sum(d["assistant"] for d in by_day.values())
    tot_t = sum(d["total"] for d in by_day.values())
    print("-" * 50)
    print(f"{'TOTAL':<12} {tot_s:>9} {tot_u:>6} {tot_a:>6} {tot_t:>7}")


if __name__ == "__main__":
    main()
