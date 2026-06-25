#!/usr/bin/env bash
# scripts/md-to-pdf.sh
# Markdown → PDF via Chrome headless (中文 OK)。
# 對齊 v2 報價單同樣 generator (HeadlessChrome metadata)。
#
# Usage:
#   ./scripts/md-to-pdf.sh <input.md>                # 同目錄、同 basename + .pdf
#   ./scripts/md-to-pdf.sh <input.md> <output.pdf>   # 指定輸出
#
# 首次跑會在 ~/.cache/claude-team-ops-md-to-pdf 建 venv 裝 markdown lib。
# 需 macOS + Google Chrome.app。

set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <input.md> [output.pdf]" >&2
    exit 1
fi

INPUT="$1"
if [ ! -f "$INPUT" ]; then
    echo "Error: file not found: $INPUT" >&2
    exit 1
fi

if [ $# -ge 2 ]; then
    OUTPUT="$2"
else
    OUTPUT="${INPUT%.md}.pdf"
fi

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [ ! -x "$CHROME" ]; then
    echo "Error: Google Chrome not found at $CHROME" >&2
    exit 1
fi

# Isolated venv 裝 markdown lib (避開 PEP 668 系統 Python 限制)
VENV_DIR="$HOME/.cache/claude-team-ops-md-to-pdf"
if [ ! -d "$VENV_DIR" ]; then
    echo "首次跑、setup venv..."
    python3 -m venv "$VENV_DIR"
    "$VENV_DIR/bin/pip" install -q markdown
fi
PYTHON="$VENV_DIR/bin/python3"

HTML="$(mktemp /tmp/md-to-pdf-XXXXXX.html)"
trap 'rm -f "$HTML"' EXIT

"$PYTHON" - "$INPUT" "$HTML" << 'PYEOF'
import sys, markdown
md_path, html_path = sys.argv[1], sys.argv[2]
with open(md_path, encoding='utf-8') as f:
    md_content = f.read()
md = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc', 'attr_list', 'def_list', 'admonition'])
body = md.convert(md_content)
html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
body {{ font-family: 'PingFang TC', 'Heiti TC', 'Microsoft JhengHei', sans-serif; max-width: 820px; margin: 40px auto; padding: 0 20px; color: #2c3e50; line-height: 1.65; font-size: 13px; }}
h1 {{ color: #1a3a5c; border-bottom: 2px solid #1a3a5c; padding-bottom: 10px; font-size: 22px; }}
h2 {{ color: #2c4870; border-bottom: 1px solid #ccd; padding-bottom: 6px; margin-top: 28px; font-size: 17px; }}
h3 {{ color: #345; font-size: 15px; margin-top: 22px; }}
table {{ border-collapse: collapse; width: 100%; margin: 14px 0; font-size: 12.5px; }}
th, td {{ border: 1px solid #99a; padding: 7px 11px; text-align: left; vertical-align: top; }}
th {{ background: #eef2f7; font-weight: 600; }}
code {{ background: #f4f4f6; padding: 2px 6px; border-radius: 3px; font-size: 12px; }}
blockquote {{ border-left: 4px solid #aac; margin: 0; padding: 4px 12px; color: #557; background: #fafbfd; }}
hr {{ border: none; border-top: 1px solid #ccc; margin: 24px 0; }}
strong {{ color: #1a3a5c; }}
@page {{ size: A4; margin: 16mm; }}
</style></head>
<body>
{body}
</body></html>"""
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)
PYEOF

"$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUTPUT" "file://$HTML" >/dev/null 2>&1

if [ -f "$OUTPUT" ]; then
    SIZE=$(ls -lh "$OUTPUT" | awk '{print $5}')
    echo "✓ PDF: $OUTPUT ($SIZE)"
else
    echo "Error: PDF generation failed" >&2
    exit 1
fi
