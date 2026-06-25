#!/usr/bin/env bash
# scripts/polish-md.sh
# Markdown paragraph segmenter for stepwise polish workflow.
# Usage:
#   ./scripts/polish-md.sh <file>             # list all segments with index + total count
#   ./scripts/polish-md.sh <file> <num>       # print one segment by index

file=$1
target=${2:-}

if [ -z "$file" ]; then
    echo "Usage: $0 <file> [segment_num]" >&2
    exit 1
fi

if [ ! -f "$file" ]; then
    echo "Error: file not found: $file" >&2
    exit 1
fi

if [ -z "$target" ]; then
    # List all segments with index
    awk 'BEGIN { RS=""; ORS="\n\n---\n\n" } { print "## Segment " NR ":\n\n" $0 }' "$file"
    awk 'BEGIN { RS=""; n=0 } { n++ } END { print "Total: " n " segments" }' "$file"
else
    # Print one segment by index
    awk -v target="$target" '
        BEGIN { RS=""; n=0 }
        { n++; if (n == target) { print "=== Segment " n " ==="; print $0; exit } }
        END { if (n < target) print "End of file. Total " n " segments." }
    ' "$file"
fi
