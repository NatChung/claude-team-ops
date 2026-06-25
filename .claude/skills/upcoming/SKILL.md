---
name: upcoming
description: List date-marked items (deadlines, scheduled tasks) from sprints/plan + daily logs + clients notes in upcoming N days. Use when user types /upcoming, asks about deadlines, scheduled items, "未來幾天 / 接下來 / 還有什麼要做". Default 14 days.
---

# upcoming — date-marked items in next N days

Wraps `scripts/upcoming.py` for explicit user-invocable query.

## When to invoke

- User types `/upcoming` or `/upcoming N`(N = 天數)
- User asks「未來 N 天要做什麼 / 還有什麼 deadline / 接下來幾天 schedule」without triggering the auto-hook keywords
- User wants different days window than the hook's default 14(e.g., 30 天 planning view)

## How to perform

1. Determine days argument:
   - If user passed a number(`/upcoming 7`)→ use 7
   - Else → default 14
2. Run from repo root:`./scripts/upcoming.py <days>`
3. Output script's stdout to user verbatim(無需 paraphrase)

## Notes

- The auto-hook(`.claude/settings.json` UserPromptSubmit → `scripts/upcoming-hook.sh`)cover conversational trigger keywords(daily / 今天 / 緊急 / 5/XX 等)
- This skill = manual entry point for explicit query or different days window
- Both skill + hook read same source(`scripts/upcoming.py`)→ update regex / scan paths in one place、both effects propagate
- Script 掃描範圍:`sprints/*/plan.md`、`sprints/*/goal.md`、`sprints/*/daily/*.md`、`clients/*/notes.md`、`clients/*/README.md`
- 自動排除:`[x]` completed、past dates、filename-embedded dates(e.g.,`2026-05-12-foo.md`)
