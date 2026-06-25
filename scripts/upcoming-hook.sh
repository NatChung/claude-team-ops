#!/bin/bash
# UserPromptSubmit hook — auto-run upcoming.py if user prompt mentions
# dates / schedule / deadlines. Output is injected into Claude context.
#
# Invoked by .claude/settings.json hooks.UserPromptSubmit.
# stdin:  hook JSON per Claude Code spec (contains "prompt" field)
# stdout: upcoming items punch list (when triggered) — becomes Claude context

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

INPUT=$(cat)

# Extract prompt — prefer jq, fallback to python3 stdlib
if command -v jq >/dev/null 2>&1; then
  PROMPT=$(printf '%s' "$INPUT" | jq -r '.prompt // empty' 2>/dev/null || echo "")
else
  PROMPT=$(printf '%s' "$INPUT" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("prompt",""))' 2>/dev/null || echo "")
fi

# Trigger keywords: 中文 + 英文 + M/DD pattern
TRIGGERS='daily|Daily|DAILY|今天|今日|今晚|明天|後天|這幾天|最近幾天|接下來|近期|緊急|排程|期限|死線|截止|還有什麼|還剩|deadline|Deadline|DEADLINE|upcoming|Upcoming|[0-9]+/[0-9]+'

if printf '%s' "$PROMPT" | grep -qE "$TRIGGERS"; then
  cd "$REPO_ROOT"
  echo "──── auto-injected by upcoming-hook (matched date/schedule keyword) ────"
  ./scripts/upcoming.py 14
  echo "──── end upcoming-hook injection ────"
fi

exit 0
