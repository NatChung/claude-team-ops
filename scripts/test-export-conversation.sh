#!/usr/bin/env bash
# Test for scripts/export-conversation.sh
# Run from repo root: bash scripts/test-export-conversation.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXPORT_SCRIPT="$SCRIPT_DIR/export-conversation.sh"

# Setup test fixture
TMPDIR=$(mktemp -d)
trap "rm -rf $TMPDIR" EXIT
mkdir -p "$TMPDIR/project"

cat > "$TMPDIR/project/session-abc123.jsonl" <<'EOF'
{"type":"user","message":{"content":"hello"}}
{"type":"assistant","message":{"content":"hi there"}}
EOF

# Run script with overridden PROJECT_DIR
OUTPUT=$(PROJECT_DIR="$TMPDIR/project" bash "$EXPORT_SCRIPT")

# Assertions
fail() { echo "FAIL: $1"; echo "--- OUTPUT ---"; echo "$OUTPUT"; exit 1; }

echo "$OUTPUT" | grep -q "Conversation export" || fail "missing header"
echo "$OUTPUT" | grep -q "session-abc123.jsonl" || fail "missing session filename"
echo "$OUTPUT" | grep -q '"type":"user"' || fail "missing user message"
echo "$OUTPUT" | grep -q '"type":"assistant"' || fail "missing assistant message"

echo "PASS"
