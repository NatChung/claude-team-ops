#!/usr/bin/env bash
# Export Claude Code conversation logs for this repo to markdown.
#
# Usage:
#   scripts/export-conversation.sh > people/<name>/conversations/2026-W<n>.md
#
# Reads .jsonl files from ~/.claude/projects/<encoded-repo-path>/ and dumps
# them as a fenced-block markdown document. Override target directory by
# setting PROJECT_DIR env var (used by tests).

set -euo pipefail

if [[ -z "${PROJECT_DIR:-}" ]]; then
  REPO_DIR="$(git rev-parse --show-toplevel)"
  ENCODED="${REPO_DIR//\//-}"
  PROJECT_DIR="$HOME/.claude/projects/${ENCODED}"
fi

if [[ ! -d "$PROJECT_DIR" ]]; then
  echo "Error: project dir not found: $PROJECT_DIR" >&2
  echo "Hint: run a Claude Code session in this repo first to create it." >&2
  exit 1
fi

echo "# Conversation export — $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo ""
echo "Source: \`$PROJECT_DIR\`"
echo ""

shopt -s nullglob
sessions=("$PROJECT_DIR"/*.jsonl)
shopt -u nullglob

if [[ ${#sessions[@]} -eq 0 ]]; then
  echo "_(no sessions found)_"
  exit 0
fi

for f in "${sessions[@]}"; do
  echo "## Session: \`$(basename "$f")\`"
  echo ""
  echo '```jsonl'
  cat "$f"
  echo '```'
  echo ""
done
