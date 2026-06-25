#!/usr/bin/env python3
"""
Build sprints/W<n>/dashboard.html from:
- sprints/W<n>/dashboard.json (canonical Sprint/PG state)
- sprints/W<n>/pre-retro/*.md (per-person frontmatter)

Usage:
    scripts/build-dashboard.py W01
    scripts/build-dashboard.py        # auto-detect highest W<n>
"""

import json
import os
import re
import sys
import glob
import html

ROLE_SLUGS = ["founder", "dev-partner", "ops-partner"]
ROLE_DISPLAY = {"founder": "Founder", "dev-partner": "Dev-Partner", "ops-partner": "Ops-Partner"}


# ---- helpers ----

def parse_frontmatter(path):
    """Parse simple `---\\nkey: value\\n---` frontmatter. Returns dict (empty if none)."""
    with open(path) as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def find_sprint_dir(arg):
    """Pick sprint dir from arg (W01) or auto-detect highest."""
    if arg:
        return f"sprints/{arg}"
    dirs = sorted(glob.glob("sprints/W*"), key=lambda p: int(re.search(r"W(\d+)", p).group(1)))
    if not dirs:
        sys.exit("No sprint dirs found.")
    return dirs[-1]


def esc(s):
    """HTML-escape but allow our limited inline tags (strong, span)."""
    if s is None:
        return ""
    s = str(s)
    # we trust the JSON content (we author it) — pass through
    return s


# ---- viz helpers ----

def parse_pct(s):
    """Extract leading integer percent from '0%' / '~28%' / 'Day 8 / 28'. Returns int or None."""
    if s is None:
        return None
    m = re.search(r"(\d+)\s*%", str(s))
    return int(m.group(1)) if m else None


def ring_class(percent):
    """Color class for a 0-100 ring based on health bands."""
    if percent is None:
        return "empty"
    if percent < 34:
        return "danger"
    if percent < 67:
        return "warn"
    return "ok"


def render_ring(percent, size=48, label_override=None, klass_override=None):
    """Inline SVG donut ring. percent: 0-100 or None.
    label_override: text inside (else 'X%').
    klass_override: force color class (e.g. 'ok' for time-used semantic where high% = bad)."""
    cls = klass_override if klass_override is not None else ring_class(percent)
    if percent is None:
        label = label_override if label_override is not None else "—"
        return f'''<svg class="ring {cls}" viewBox="0 0 36 36" width="{size}" height="{size}" role="img" aria-label="no data">
  <circle cx="18" cy="18" r="15.915" class="ring-track" />
  <text x="18" y="22" text-anchor="middle" class="ring-text">{label}</text>
</svg>'''
    p = max(0, min(100, int(percent)))
    dash = f"{p} {100 - p}"
    label = label_override if label_override is not None else f"{p}%"
    return f'''<svg class="ring {cls}" viewBox="0 0 36 36" width="{size}" height="{size}" role="img" aria-label="{p} percent">
  <g transform="rotate(-90 18 18)">
    <circle cx="18" cy="18" r="15.915" class="ring-track" />
    <circle cx="18" cy="18" r="15.915" class="ring-fill" stroke-dasharray="{dash}" />
  </g>
  <text x="18" y="22" text-anchor="middle" class="ring-text">{label}</text>
</svg>'''


def compute_sections(pg_kvms):
    """Group KVMs by section, preserving first-appearance order. Counts pass/warn/fail."""
    from collections import OrderedDict
    sections = OrderedDict()
    for k in pg_kvms:
        sec = k["section"]
        if sec not in sections:
            sections[sec] = {"pass": 0, "warn": 0, "fail": 0, "total": 0, "items": []}
        sc = k.get("status_class", "fail")
        if sc in sections[sec]:
            sections[sec][sc] += 1
        sections[sec]["total"] += 1
        sections[sec]["items"].append(k)
    return sections


def parse_day_window(pg_scores):
    """Find 'Day X / Y' in pg_scores values. Returns (x, y, percent) or (None, None, None)."""
    for s in pg_scores:
        m = re.search(r"Day\s+(\d+)\s*/\s*(\d+)", str(s.get("value", "")))
        if m:
            x, y = int(m.group(1)), int(m.group(2))
            return x, y, round(x / y * 100) if y else 0
    return None, None, None


def compute_daily_coverage(sprint_dir):
    """
    Scan daily/*.md for each sprint day. Per person (Founder/Dev-Partner/Ops-Partner), check if ## Name section exists.
    Returns list of day dicts sorted ascending. Each day: {date, label, weekday, is_future, founder, dev-partner, ops-partner}
    Status per person: 'done' | 'missing' | 'future'
    """
    from datetime import date, timedelta

    daily_dir = os.path.join(sprint_dir, "daily")
    today = date.today()

    daily_files = {}
    if os.path.isdir(daily_dir):
        for fn in os.listdir(daily_dir):
            m = re.match(r"^(\d{4}-\d{2}-\d{2})\.md$", fn)
            if m:
                daily_files[m.group(1)] = os.path.join(daily_dir, fn)

    if not daily_files:
        return []

    first_date = date.fromisoformat(sorted(daily_files.keys())[0])
    sprint_start = first_date - timedelta(days=first_date.weekday())  # Monday
    sprint_end = sprint_start + timedelta(days=6)

    def has_section(filepath, name):
        try:
            with open(filepath) as f:
                content = f.read()
            return bool(re.search(rf"^##\s+{re.escape(name)}", content, re.MULTILINE | re.IGNORECASE))
        except Exception:
            return False

    days = []
    d = sprint_start
    while d <= sprint_end:
        ds = d.isoformat()
        fp = daily_files.get(ds)
        entry = {
            "date": ds,
            "label": f"{d.month}/{d.day}",
            "weekday": ["一", "二", "三", "四", "五", "六", "日"][d.weekday()],
            "is_future": d > today,
        }
        for person in ROLE_SLUGS:
            if d > today:
                entry[person] = "future"
            elif fp and has_section(fp, ROLE_DISPLAY[person]):
                entry[person] = "done"
            else:
                entry[person] = "missing"
        days.append(entry)
        d += timedelta(days=1)

    return days


# ---- render ----

def render(data, people, coverage=None):
    sprint = data["sprint"]
    scores_html = "\n".join(
        f'''        <div class="score {s['style']}">
          <div class="num">{esc(s['value'])}</div>
          <div class="label">{esc(s['label'])}</div>
          <div class="note">{esc(s['note'])}</div>
        </div>'''
        for s in data["sprint_scores"]
    )
    # Sprint 4 軸 — horizontal bar chart (replaces the old table)
    def _axis_width(sc):
        return 100 if sc == "pass" else (50 if sc == "warn" else 0)
    axes_html = "\n".join(
        f'''      <div class="axis-item">
        <div class="axis-row">
          <div class="axis-name-cell">
            <div class="axis-name">{esc(a['name'])}</div>
            <div class="axis-target">{esc(a['target'])}</div>
          </div>
          <div class="axis-bar"><div class="axis-bar-fill {a.get('score_class', 'fail')}" style="width: {_axis_width(a.get('score_class', 'fail'))}%"></div></div>
          <div class="axis-result {a.get('score_class', 'fail')}">{esc(a['score'])}{' <span class="badge">⚠️ EASY</span>' if a.get('easy') else ''}</div>
        </div>
        <div class="axis-why">{esc(a['why'])}</div>
      </div>'''
        for a in data["sprint_axes"]
    )

    # PG section summary (Cash / Funnel / A2I aggregates) for status strip + KVM heatmap chips
    sections = compute_sections(data["pg_kvms"])
    day_x, day_y, day_pct = parse_day_window(data["pg_scores"])

    # Status strip widgets — PG window ring + per-section heatmap
    strip_widgets = []
    if day_x is not None:
        # Time-used semantic: low % = lots left = ok, high % = running out = danger
        time_class = "danger" if day_pct >= 75 else ("warn" if day_pct >= 50 else "ok")
        strip_widgets.append(f'''    <div class="strip-widget">
      <div class="widget-ring">{render_ring(day_pct, size=52, klass_override=time_class)}</div>
      <div class="widget-body">
        <div class="widget-label">PG window</div>
        <div class="widget-value">Day {day_x} / {day_y}</div>
        <div class="widget-note">{day_pct}% time used</div>
      </div>
    </div>''')
    for sec_name, sec in sections.items():
        p, w, f_, t = sec["pass"], sec["warn"], sec["fail"], sec["total"]
        # Health class: hit ratio decides border color
        ratio = (p + 0.5 * w) / t if t else 0
        widget_cls = "ok" if ratio >= 0.75 else ("partial" if ratio >= 0.34 else "attention")
        chips = "".join(
            f'<span class="kvm-chip {item.get("status_class", "fail")}" title="{esc(item["name"])} — {esc(item["status"])}"></span>'
            for item in sec["items"]
        )
        summary = f"{p}/{t} hit"
        if w:
            summary += f" · {w} partial"
        strip_widgets.append(f'''    <div class="strip-widget {widget_cls}">
      <div class="widget-body">
        <div class="widget-label">{esc(sec_name)} 軸</div>
        <div class="widget-dots">{chips}</div>
        <div class="widget-value">{esc(summary)}</div>
      </div>
    </div>''')
    status_strip_html = '\n'.join(strip_widgets)

    # KVM section heatmap row (lives above the KVM detail table inside the PG section)
    kvm_strip_cards = []
    for sec_name, sec in sections.items():
        p, w, f_, t = sec["pass"], sec["warn"], sec["fail"], sec["total"]
        chips = "".join(
            f'<span class="kvm-chip {item.get("status_class", "fail")}" title="{esc(item["name"])} — {esc(item["status"])}"></span>'
            for item in sec["items"]
        )
        summary = f"{p}/{t} hit"
        if w:
            summary += f" · {w} partial"
        kvm_strip_cards.append(f'''        <div class="kvm-section">
          <div class="kvm-section-name">{esc(sec_name)}</div>
          <div class="widget-dots">{chips}</div>
          <div class="kvm-section-summary">{esc(summary)}</div>
        </div>''')
    kvm_strip_html = '\n'.join(kvm_strip_cards)
    pg_scores_html = "\n".join(
        f'''        <div class="score {s['style']}">
          <div class="num">{esc(s['value'])}</div>
          <div class="label">{esc(s['label'])}</div>
          <div class="note">{esc(s['note'])}</div>
        </div>'''
        for s in data["pg_scores"]
    )
    pg_kvms_html = "\n".join(
        f'''          <tr><td>{'<strong>' + esc(k['section']) + '</strong>' if i == 0 or data['pg_kvms'][i-1]['section'] != k['section'] else esc(k['section'])}</td><td>{esc(k['name'])}</td><td>{esc(k['target'])}</td><td>{esc(k['current'])}</td><td class="{k['status_class']}">{esc(k['status'])}</td></tr>'''
        for i, k in enumerate(data["pg_kvms"])
    )

    pg_hypothesis_items = "\n".join(
        f'''        <div class="hypothesis-item">
          <div class="hypothesis-label">{esc(p['label'])}</div>
          <div class="hypothesis-text">{esc(p['text'])}</div>
          <div class="hypothesis-q">→ {esc(p['retro_q'])}</div>
        </div>'''
        for p in data.get("pg_hypothesis_parts", [])
    )
    pg_hypothesis_html = f'''      <div class="hypothesis-list">
{pg_hypothesis_items}
      </div>'''

    # ---- Collapsed-state summaries (rendered in <summary> for each section) ----

    def _truncate(s, n=48):
        s = str(s)
        return s[:n].rstrip() + "…" if len(s) > n else s

    # PG summary
    pg_pass = sum(1 for k in data["pg_kvms"] if k.get("status_class") == "pass")
    pg_warn = sum(1 for k in data["pg_kvms"] if k.get("status_class") == "warn")
    pg_total = len(data["pg_kvms"])
    pg_day_bit = f"Day {day_x}/{day_y}" if day_x is not None else ""
    pg_summary_text = f"{pg_total} KVM · {pg_pass} pass · {pg_warn} partial"
    if pg_day_bit:
        pg_summary_text += f" · {pg_day_bit}"

    # Sprint summary
    sprint_pass = sum(1 for a in data["sprint_axes"] if a.get("score_class") == "pass")
    sprint_warn = sum(1 for a in data["sprint_axes"] if a.get("score_class") == "warn")
    sprint_total = len(data["sprint_axes"])
    sprint_real = next((s["value"] for s in data["sprint_scores"] if s.get("style") == "real"), "?")
    sprint_dots = "".join(
        f'<span class="kvm-chip {a.get("score_class", "fail")}" title="{esc(a["name"])}"></span>'
        for a in data["sprint_axes"]
    )
    sprint_summary_text = f"{sprint_total} 軸 · {sprint_pass}/{sprint_total} hit · 處境真分 {sprint_real}"

    # Pre-retro 個人 summary (3 人 inline 分數)
    person_inline = []
    for nl in ROLE_SLUGS:
        p_fm = people.get(nl)
        label = ROLE_DISPLAY[nl]
        if p_fm and p_fm.get("most_need_improve"):
            person_inline.append(f"{label} {p_fm.get('sprint_score_real', '?')}")
        else:
            person_inline.append(f"{label} 待")
    preretro_summary_text = "3 人 · " + " · ".join(person_inline)

    # AI 綜合 summary
    rc = data.get("retro_consensus")
    ai_summary_html = ""
    if rc and rc.get("synthesis_phases"):
        intro_plain = re.sub(r"<[^>]+>", "", rc.get("synthesis_intro", ""))
        intro_short = _truncate(intro_plain.split("：")[0] if "：" in intro_plain else intro_plain, 26)
        chips = " ".join(
            f'<span class="phase-chip">{esc(ph["name"].split("（")[0])}</span>'
            for ph in rc["synthesis_phases"]
        )
        ai_summary_html = f'{esc(intro_short)} · {chips}'

    # Retro 大匯總結論 section (final consensus, surface at top)
    rs = data.get("retro_summary")
    retro_summary_html = ""
    if rs:
        per_person_items = "\n".join(
            f'''          <li><strong>{esc(it['name'])}</strong> <span class="badge {it.get('shift_class', '')}">{esc(it.get('shift_label', ''))}</span> — {it.get('text', '')}</li>'''
            for it in rs.get("per_person", [])
        )
        next_plan_items = "\n".join(
            f'''          <li>{it}</li>''' for it in rs.get("next_sprint_plan_inputs", [])
        )
        admin_items = "\n".join(
            f'''          <li>{it}</li>''' for it in rs.get("admin", [])
        )
        outstanding_html = (
            f'''      <div class="highlight" style="margin-top:10px;"><strong>Outstanding:</strong> {esc(rs.get('outstanding', ''))}</div>'''
            if rs.get("outstanding") else ""
        )
        retro_summary_html = f'''  <section>
    <details class="section-collapsible" open>
      <summary>
        <h2>🎯 {esc(rs.get('title', 'Retro 大匯總結論'))}</h2>
        <span class="summary-meta">{esc(rs.get('subtitle', ''))}</span>
      </summary>
      <div class="card">
        <h3>三人 frontmatter 整合 outcome</h3>
        <ul class="consensus-list">
{per_person_items}
        </ul>
      </div>
      <div class="card">
        <h3>下個 Sprint plan 必處理 input</h3>
        <ol class="consensus-list">
{next_plan_items}
        </ol>
      </div>
      <div class="card">
        <h3>Admin / 落實項</h3>
        <ul class="consensus-list">
{admin_items}
        </ul>
      </div>
{outstanding_html}
    </details>
  </section>'''

    # Daily coverage section
    daily_coverage_html = ""
    if coverage:
        DISPLAY = ROLE_DISPLAY
        done_total = {p: sum(1 for d in coverage if d[p] == "done") for p in DISPLAY}
        past_total = sum(1 for d in coverage if not d["is_future"])
        summary_bits = " · ".join(f"{DISPLAY[p]} {done_total[p]}/{past_total}" for p in DISPLAY)
        rows_html = ""
        for person, label in DISPLAY.items():
            cells = "".join(
                f'<div class="daily-cell {d[person]}" title="{d["date"]} {label} {"✓" if d[person]=="done" else ("✗" if d[person]=="missing" else "未到")}">'
                f'<span class="day-label">{d["label"]}</span>'
                f'<span class="day-wd">{d["weekday"]}</span>'
                f'</div>'
                for d in coverage
            )
            rows_html += f'''      <div class="daily-row">
        <div class="daily-person-label">{label}</div>
        <div class="daily-cells">{cells}</div>
      </div>\n'''
        daily_coverage_html = f'''  <section>
    <details class="section-collapsible" open>
      <summary>
        <h2>每日 daily 出席</h2>
        <span class="summary-meta">{esc(summary_bits)}</span>
      </summary>
      <div class="card">
        <div class="daily-grid">
{rows_html}        </div>
      </div>
    </details>
  </section>'''

    # Per-person cards
    canonical_name = "founder"  # Founder 為 repo 主編、canonical Sprint/PG source
    undone_per_person = data.get("undone_per_person", {})
    founder_retro_feedback = data.get("founder_retro_feedback")
    dev_partner_retro_feedback = data.get("dev-partner_retro_feedback")
    ops_partner_retro_feedback = data.get("ops-partner_retro_feedback")
    feedback_by_person = {"founder": founder_retro_feedback, "dev-partner": dev_partner_retro_feedback, "ops-partner": ops_partner_retro_feedback}
    people_html_parts = []
    for name_lower in ROLE_SLUGS:
        p = people.get(name_lower)
        if p and p.get("most_need_improve"):
            display_name = p.get("name", ROLE_DISPLAY[name_lower])
            undone = undone_per_person.get(name_lower, [])
            undone_html = ""
            if undone:
                undone_rows = "\n".join(
                    f'''              <tr><td>{esc(u['item'])}</td><td class="{u['status_class']}"><strong>{esc(u['status'])}</strong></td><td>{esc(u['why'])}</td></tr>'''
                    for u in undone
                )
                undone_html = f'''
        <details open>
          <summary>{sprint} 該做沒做 / 沒做法 list ({len(undone)} 條)</summary>
          <table>
            <thead><tr><th>Item</th><th>狀態</th><th>Why</th></tr></thead>
            <tbody>
{undone_rows}
            </tbody>
          </table>
        </details>'''

            # Per-person retro feedback (Ops-Partner/Dev-Partner/Founder 互相補充)
            feedback_html = ""
            fb_data = feedback_by_person.get(name_lower)
            if fb_data:
                fb_rows = "\n".join(
                    f'''              <tr><td class="fb-from">{esc(it['from'])}</td><td>{esc(it['observation'])}</td><td class="fb-action">{esc(it['action'])}</td></tr>'''
                    for it in fb_data.get("items", [])
                )
                feedback_html = f'''
        <details open>
          <summary>{esc(fb_data['title'])}</summary>
          <table>
            <thead><tr><th>來自</th><th>觀察 / 問題</th><th>建議行動</th></tr></thead>
            <tbody>
{fb_rows}
            </tbody>
          </table>
        </details>'''

            sprint_pct = parse_pct(p.get('sprint_score_real'))
            pg_pct = parse_pct(p.get('pg_score_real'))
            most_need_short = _truncate(p.get('most_need_improve', ''), 60)
            people_html_parts.append(f'''      <div class="person done">
        <details class="person-collapsible">
          <summary>
            <div class="person-ring">{render_ring(sprint_pct, size=56)}</div>
            <div class="person-info">
              <h3>{esc(display_name)} ✓ <span class="person-pg-score">處境 {esc(p.get('sprint_score_real', '?'))} · PG {esc(p.get('pg_score_real', '?'))}</span></h3>
              <div class="person-summary-line">最需改:{esc(most_need_short)}</div>
            </div>
          </summary>
          <div class="person-body">
            <div class="highlight">
              <strong>最需改 1 件事:</strong>
              {esc(p.get('most_need_improve', ''))}
              <br><br>
              <strong>下週第一個動作:</strong>
              {esc(p.get('next_sprint_first_action', ''))}
            </div>{undone_html}{feedback_html}
            <p class="person-meta">
              詳:<code>sprints/{sprint}/pre-retro/{name_lower}.md</code>
            </p>
          </div>
        </details>
      </div>''')
        else:
            people_html_parts.append(f'''      <div class="person pending">
        <div class="person-header">
          <div class="person-ring">{render_ring(None, size=56)}</div>
          <div class="person-info">
            <h3>{ROLE_DISPLAY[name_lower]}</h3>
            <p class="status">待 pre-retro</p>
          </div>
        </div>
      </div>''')
    people_html = "\n\n".join(people_html_parts)

    # Prior sprint synthesis audit (上個 Sprint → 本 Sprint 落地審查, retro 大匯總 step 0)
    psa = data.get("prior_sprint_audit")
    prior_audit_html = ""
    if psa and psa.get("rows"):
        audit_rows = "\n".join(
            f'''              <tr><td>{esc(r['phase'])}</td><td>{r['rule']}</td><td>{esc(r['in_claude_md'])}</td><td class="{r.get('status_class', '')}">{esc(r['applied'])}</td></tr>'''
            for r in psa["rows"]
        )
        prior_audit_html = f'''      <div class="card">
        <h3>{esc(psa.get('title', '上 sprint synthesis 落地審查'))}</h3>
        <p class="muted" style="margin-top:0;">{psa.get('intro', '')}</p>
        <table>
          <thead><tr><th>階段</th><th>規矩</th><th>進 CLAUDE.md?</th><th>下 sprint 做到?</th></tr></thead>
          <tbody>
{audit_rows}
          </tbody>
        </table>
        <div class="highlight" style="margin-top:10px;">{psa.get('verdict', '')}</div>
      </div>'''

    # AI synthesis section (rc already fetched above for summary metric)
    if rc and rc.get("synthesis_phases"):
        phase_blocks = "\n".join(
            f'''        <div class="card">
          <h3>{esc(p['name'])}</h3>
          <ul class="consensus-list">
{chr(10).join(f"            <li>{esc(it)}</li>" for it in p['items'])}
          </ul>
        </div>'''
            for p in rc.get("synthesis_phases", [])
        )
        retro_consensus_html = f'''  <section>
    <details class="section-collapsible">
      <summary>
        <h2>AI 綜合建議({sprint} retro 三人共識 + 證據)</h2>
        <span class="summary-meta">{ai_summary_html}</span>
      </summary>
{prior_audit_html}
      <div class="highlight" style="margin-bottom: 12px;">{rc.get('synthesis_intro', '')}</div>
{phase_blocks}
    </details>
  </section>'''
    else:
        retro_consensus_html = ""

    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>claude-team-ops dashboard — {sprint} ({data['pg_window'].split(' ')[0]})</title>
<style>
  :root {{
    --bg:        oklch(98.5% 0.005 240);
    --bg-2:      oklch(96.5% 0.008 240);
    --card:      oklch(99.5% 0.003 240);
    --ink:       oklch(20%   0.01  240);
    --muted:     oklch(45%   0.012 240);
    --border:    oklch(92%   0.006 240);

    --red:       oklch(55%   0.20  25);
    --amber:     oklch(60%   0.17  65);
    --green:     oklch(50%   0.15 150);
    --blue:      oklch(55%   0.18 240);

    --red-tint:    oklch(97% 0.025  25);
    --amber-tint:  oklch(97% 0.04   75);
    --green-tint:  oklch(97% 0.025 150);
    --blue-tint:   oklch(97% 0.025 240);
    --red-edge:    oklch(80% 0.10   25);
    --amber-edge:  oklch(82% 0.10   70);
    --green-edge:  oklch(80% 0.09  150);
    --blue-edge:   oklch(80% 0.10  240);
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang TC", "Microsoft JhengHei", "Noto Sans TC", sans-serif; background: var(--bg); color: var(--ink); line-height: 1.55; font-size: 15px; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1100px; margin: 0 auto; padding: 24px 16px 64px; }}
  header {{ margin-bottom: 20px; }}
  header h1 {{ margin: 0 0 6px; font-size: 22px; font-weight: 700; letter-spacing: -0.01em; }}
  header .meta {{ color: var(--muted); font-size: 13px; }}
  section {{ margin-top: 28px; }}
  h2 {{ margin: 0 0 12px; font-size: 16px; font-weight: 700; color: var(--ink); border-bottom: 2px solid var(--ink); padding-bottom: 4px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 14px 16px; margin-bottom: 10px; }}
  .card h3 {{ margin: 0 0 10px; font-size: 14px; font-weight: 600; color: var(--ink); }}

  /* Scores */
  .scores {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }}
  .score {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 16px; }}
  .score .num {{ font-size: 36px; font-weight: 700; line-height: 1; }}
  .score .label {{ font-size: 12px; color: var(--muted); margin-top: 6px; text-transform: uppercase; letter-spacing: 0.05em; }}
  .score .note {{ font-size: 12px; color: var(--muted); margin-top: 8px; }}
  .score.real {{ border-color: var(--red-edge); }}
  .score.real .num {{ color: var(--red); }}
  .score.cope {{ background: var(--bg-2); }}
  .score.cope .num {{ color: var(--muted); }}
  .score.info {{ border-color: var(--blue-edge); }}
  .score.info .num {{ color: var(--blue); }}

  /* Tables */
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); }}
  th {{ font-weight: 600; color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; }}
  td.score-cell {{ font-weight: 700; }}
  .pass {{ color: var(--green); }}
  .fail {{ color: var(--red); }}
  .warn {{ color: var(--amber); }}
  .badge {{ display: inline-block; padding: 1px 6px; border-radius: 4px; background: var(--amber-tint); color: var(--amber); font-size: 11px; font-weight: 600; margin-left: 6px; vertical-align: middle; }}
  .badge.warn {{ background: var(--amber-tint); color: var(--amber); }}
  .badge.pass {{ background: var(--green-tint); color: var(--green); }}
  .badge.fail {{ background: var(--red-tint); color: var(--red); }}

  /* Highlight callout (no side-stripe) */
  .highlight {{ background: var(--amber-tint); border: 1px solid var(--amber-edge); padding: 12px 14px; border-radius: 6px; margin: 8px 0; }}
  .highlight strong {{ color: var(--ink); }}

  /* PG Hypothesis (flat list inside card, no nested cards) */
  .hypothesis-list {{ margin: 0; }}
  .hypothesis-item {{ padding: 12px 0; border-bottom: 1px solid var(--border); }}
  .hypothesis-item:first-child {{ padding-top: 0; }}
  .hypothesis-item:last-child {{ padding-bottom: 0; border-bottom: none; }}
  .hypothesis-label {{ font-weight: 600; color: var(--ink); font-size: 13px; margin-bottom: 4px; }}
  .hypothesis-text {{ margin: 4px 0; }}
  .hypothesis-q {{ font-size: 13px; color: var(--amber); font-style: italic; margin-top: 4px; }}

  /* People cards (no side-stripe, bg tint signals state) */
  .people {{ display: flex; flex-direction: column; gap: 10px; }}
  .person {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 14px 16px; }}
  .person h3 {{ margin: 0 0 8px; font-size: 15px; font-weight: 700; }}
  .person .status {{ color: var(--muted); font-size: 13px; font-style: italic; }}
  .person.done {{ background: var(--green-tint); border-color: var(--green-edge); }}
  .person.done .highlight {{ background: var(--card); border-color: var(--border); }}
  .person.pending {{ background: var(--bg-2); border-style: dashed; }}
  .person-meta {{ font-size: 13px; color: var(--muted); margin-top: 8px; }}

  /* Collapsible details */
  details {{ margin-top: 10px; }}
  details summary {{ cursor: pointer; font-weight: 600; font-size: 13px; color: var(--muted); padding: 4px 0; user-select: none; transition: color 150ms ease-out; }}
  details summary:hover {{ color: var(--ink); }}
  details summary:focus-visible {{ outline: 2px solid var(--blue); outline-offset: 2px; border-radius: 2px; }}
  details[open] summary {{ color: var(--ink); }}
  details table {{ font-size: 13px; margin-top: 8px; }}

  /* Retro feedback cells */
  .fb-from {{ font-weight: 600; min-width: 80px; }}
  .fb-action {{ color: var(--blue); }}

  /* Consensus phase list */
  .consensus-list {{ margin: 6px 0 0 16px; padding: 0; }}
  .consensus-list li {{ margin: 4px 0; }}

  /* ===== Viz layer ===== */

  /* Top status strip (glance row under header) */
  .status-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 10px;
    margin-top: 18px;
  }}
  .strip-widget {{
    display: flex;
    align-items: center;
    gap: 12px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 12px 14px;
    min-height: 76px;
  }}
  .strip-widget.attention {{ border-color: var(--red-edge); background: var(--red-tint); }}
  .strip-widget.partial   {{ border-color: var(--amber-edge); background: var(--amber-tint); }}
  .strip-widget.ok        {{ border-color: var(--green-edge); background: var(--green-tint); }}
  .strip-widget.warn      {{ border-color: var(--amber-edge); }}
  .strip-widget.danger    {{ border-color: var(--red-edge); }}
  .widget-body {{ display: flex; flex-direction: column; gap: 3px; min-width: 0; flex: 1; }}
  .widget-label {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600; }}
  .widget-value {{ font-size: 14px; font-weight: 700; color: var(--ink); }}
  .widget-note  {{ font-size: 12px; color: var(--muted); }}
  .widget-dots  {{ display: flex; gap: 4px; flex-wrap: wrap; margin: 2px 0; }}
  .widget-ring  {{ flex-shrink: 0; }}

  /* SVG ring */
  .ring {{ display: block; }}
  .ring .ring-track {{ fill: none; stroke: var(--border); stroke-width: 3; }}
  .ring .ring-fill  {{ fill: none; stroke: var(--blue); stroke-width: 3; stroke-linecap: round; transition: stroke-dasharray 250ms ease-out; }}
  .ring.danger .ring-fill {{ stroke: var(--red); }}
  .ring.warn   .ring-fill {{ stroke: var(--amber); }}
  .ring.ok     .ring-fill {{ stroke: var(--green); }}
  .ring.empty  .ring-track {{ stroke-dasharray: 2 3; }}
  .ring .ring-text {{ font-size: 9px; font-weight: 700; fill: var(--ink); font-family: inherit; }}
  .ring.danger .ring-text {{ fill: var(--red); }}
  .ring.ok     .ring-text {{ fill: var(--green); }}
  .ring.empty  .ring-text {{ fill: var(--muted); font-weight: 500; }}

  /* KVM chip (used in widgets + section strip) */
  .kvm-chip {{
    width: 16px; height: 16px;
    border-radius: 3px;
    background: var(--bg-2);
    border: 1px solid var(--border);
    display: inline-block;
    cursor: help;
    transition: transform 120ms ease-out;
  }}
  .kvm-chip:hover {{ transform: scale(1.15); }}
  .kvm-chip.pass {{ background: var(--green); border-color: var(--green-edge); }}
  .kvm-chip.warn {{ background: var(--amber); border-color: var(--amber-edge); }}
  .kvm-chip.fail {{ background: var(--card); border-color: var(--red-edge); }}

  /* KVM section heatmap strip (sits above the KVM detail table in PG section) */
  .kvm-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 10px;
    margin-bottom: 14px;
  }}
  .kvm-section {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 10px 12px;
  }}
  .kvm-section-name {{ font-size: 13px; font-weight: 700; color: var(--ink); margin-bottom: 6px; }}
  .kvm-section .widget-dots {{ margin-bottom: 6px; }}
  .kvm-section-summary {{ font-size: 12px; color: var(--muted); }}

  /* Sprint axis bars (replaces 4-row breakdown table) */
  .axes-list {{ display: flex; flex-direction: column; }}
  .axis-item {{ padding: 12px 0; border-bottom: 1px solid var(--border); }}
  .axis-item:first-child {{ padding-top: 0; }}
  .axis-item:last-child {{ border-bottom: none; padding-bottom: 0; }}
  .axis-row {{
    display: grid;
    grid-template-columns: minmax(140px, 1fr) minmax(140px, 2fr) 130px;
    gap: 14px;
    align-items: center;
  }}
  .axis-name-cell {{ display: flex; flex-direction: column; gap: 2px; min-width: 0; }}
  .axis-name {{ font-weight: 600; font-size: 14px; color: var(--ink); }}
  .axis-target {{ font-size: 12px; color: var(--muted); }}
  .axis-bar {{
    height: 10px;
    background: var(--bg-2);
    border: 1px solid var(--border);
    border-radius: 5px;
    overflow: hidden;
  }}
  .axis-bar-fill {{ height: 100%; transition: width 300ms ease-out; }}
  .axis-bar-fill.pass {{ background: var(--green); }}
  .axis-bar-fill.warn {{ background: var(--amber); }}
  .axis-bar-fill.fail {{ background: transparent; }}
  .axis-result {{ font-size: 13px; font-weight: 700; text-align: right; }}
  .axis-result.pass {{ color: var(--green); }}
  .axis-result.fail {{ color: var(--red); }}
  .axis-result.warn {{ color: var(--amber); }}
  .axis-why {{ font-size: 13px; color: var(--muted); margin-top: 8px; }}

  /* Person header (ring + name/scores) */
  .person-header {{ display: flex; align-items: center; gap: 14px; margin-bottom: 10px; }}
  .person-info {{ flex: 1; min-width: 0; }}
  .person-info h3 {{ margin: 0 0 2px; }}
  .person-scores {{ margin: 0; font-size: 14px; display: flex; gap: 12px; flex-wrap: wrap; }}
  .person-pg-score {{ color: var(--muted); font-size: 13px; }}
  .person-ring {{ flex-shrink: 0; }}

  /* Section-level collapsible (PG / Sprint / Pre-retro / AI) — overrides generic `details summary` rules */
  details.section-collapsible {{ margin: 0; }}
  details.section-collapsible > summary {{
    display: flex;
    align-items: baseline;
    gap: 12px;
    border-bottom: 2px solid var(--ink);
    padding: 4px 0;
    margin: 0 0 12px;
    cursor: pointer;
    list-style: none;
    user-select: none;
    color: var(--ink);
    font-weight: normal;
    text-transform: none;
    font-size: inherit;
    flex-wrap: wrap;
  }}
  details.section-collapsible > summary::-webkit-details-marker {{ display: none; }}
  details.section-collapsible > summary::marker {{ display: none; }}
  details.section-collapsible > summary::before {{
    content: '▸';
    display: inline-block;
    font-size: 13px;
    color: var(--muted);
    flex-shrink: 0;
    width: 12px;
    transition: transform 180ms ease-out;
  }}
  details.section-collapsible[open] > summary::before {{ transform: rotate(90deg); }}
  details.section-collapsible > summary > h2 {{
    margin: 0;
    border-bottom: none;
    padding-bottom: 0;
    flex: 0 0 auto;
  }}
  details.section-collapsible > summary > .summary-meta {{
    font-size: 13px;
    color: var(--muted);
    font-weight: 400;
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-left: auto;
  }}
  details.section-collapsible > summary:hover {{ background: var(--bg-2); }}
  details.section-collapsible > summary:focus-visible {{ outline: 2px solid var(--blue); outline-offset: 2px; border-radius: 2px; }}
  .phase-chip {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    background: var(--bg-2);
    border: 1px solid var(--border);
    font-size: 12px;
    color: var(--ink);
  }}

  /* Per-person card collapsible */
  details.person-collapsible {{ margin: 0; }}
  details.person-collapsible > summary {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 0;
    cursor: pointer;
    list-style: none;
    user-select: none;
    color: var(--ink);
    font-weight: normal;
    text-transform: none;
    font-size: inherit;
  }}
  details.person-collapsible > summary::-webkit-details-marker {{ display: none; }}
  details.person-collapsible > summary::marker {{ display: none; }}
  details.person-collapsible > summary::after {{
    content: '▸';
    display: inline-block;
    font-size: 14px;
    color: var(--muted);
    margin-left: auto;
    flex-shrink: 0;
    transition: transform 180ms ease-out;
  }}
  details.person-collapsible[open] > summary::after {{ transform: rotate(90deg); }}
  details.person-collapsible > summary .person-info {{ flex: 1; min-width: 0; }}
  details.person-collapsible > summary .person-info h3 {{ margin: 0 0 4px; }}
  .person-summary-line {{
    font-size: 13px;
    color: var(--muted);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .person-body {{ margin-top: 12px; }}

  /* Daily attendance grid */
  .daily-grid {{ display: flex; flex-direction: column; gap: 8px; }}
  .daily-row {{ display: flex; align-items: center; gap: 8px; }}
  .daily-person-label {{ width: 52px; font-size: 13px; font-weight: 600; color: var(--ink); flex-shrink: 0; }}
  .daily-cells {{ display: flex; gap: 4px; flex-wrap: nowrap; }}
  .daily-cell {{
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    width: 42px; height: 42px; border-radius: 5px; border: 1px solid var(--border);
    font-size: 11px; font-weight: 600; cursor: default;
    transition: transform 120ms ease-out;
  }}
  .daily-cell:hover {{ transform: scale(1.08); }}
  .daily-cell .day-label {{ font-size: 11px; line-height: 1; }}
  .daily-cell .day-wd {{ font-size: 10px; color: inherit; opacity: 0.75; margin-top: 2px; }}
  .daily-cell.done {{ background: var(--green-tint); border-color: var(--green-edge); color: var(--green); }}
  .daily-cell.missing {{ background: var(--red-tint); border-color: var(--red-edge); color: var(--red); }}
  .daily-cell.future {{ background: var(--bg-2); border-color: var(--border); color: var(--muted); }}

  footer {{ margin-top: 40px; color: var(--muted); font-size: 12px; text-align: center; }}
  footer code {{ background: var(--bg-2); padding: 1px 5px; border-radius: 3px; }}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <h1>claude-team-ops — {sprint} dashboard</h1>
    <div class="meta">{esc(data['sprint_window_label'])}</div>
  </header>

  <section class="status-strip" aria-label="Sprint status at a glance">
{status_strip_html}
  </section>

{daily_coverage_html}

  <section>
    <details class="section-collapsible" open>
      <summary>
        <h2>{esc(data['pg_name'])} roll-up({esc(data['pg_window'])})</h2>
        <span class="summary-meta">{esc(pg_summary_text)}</span>
      </summary>

      <div class="card" style="margin-bottom: 14px;">
        <h3>PG Hypothesis — retro 逐條對</h3>
{pg_hypothesis_html}
      </div>

      <div class="scores">
{pg_scores_html}
      </div>
      <div class="card" style="margin-top: 14px;">
        <h3>{esc(data['pg_name'])} KVM {len(data['pg_kvms'])} 條 breakdown</h3>
        <div class="kvm-strip">
{kvm_strip_html}
        </div>
        <table>
          <thead><tr><th>區塊</th><th>KVM</th><th>Target</th><th>當前</th><th>達?</th></tr></thead>
          <tbody>
{pg_kvms_html}
          </tbody>
        </table>
      </div>
      <div class="highlight" style="margin-top: 14px;">
        <strong>Sprint vs PG 校準:</strong> {data['sprint_pg_calibration']}
      </div>
    </details>
  </section>

  <section>
    <details class="section-collapsible">
      <summary>
        <h2>本 Sprint 分數</h2>
        <span class="summary-meta">{esc(sprint_summary_text)} <span class="widget-dots">{sprint_dots}</span></span>
      </summary>

      <div class="scores">
{scores_html}
      </div>
      <div class="card" style="margin-top: 14px;">
        <h3>4 軸 breakdown</h3>
        <div class="axes-list">
{axes_html}
        </div>
      </div>
    </details>
  </section>

  <section>
    <details class="section-collapsible">
      <summary>
        <h2>Pre-retro 個人摘要</h2>
        <span class="summary-meta">{esc(preretro_summary_text)}</span>
      </summary>
      <div class="people">

{people_html}

      </div>
    </details>
  </section>

  {retro_consensus_html}

{retro_summary_html}

  <footer>
    Generated from <code>{sprint}/dashboard.json</code> + <code>{sprint}/pre-retro/*.md</code> frontmatter | rebuild: <code>scripts/build-dashboard.py {sprint}</code>
  </footer>

</div>
</body>
</html>
'''


# ---- main ----

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    sprint_dir = find_sprint_dir(arg)
    sprint_name = os.path.basename(sprint_dir)

    json_path = os.path.join(sprint_dir, "dashboard.json")
    if os.path.exists(json_path):
        with open(json_path) as f:
            data = json.load(f)
    else:
        data = {
            "sprint": sprint_name,
            "sprint_window_label": sprint_name,
            "pg_name": "Product Goal",
            "pg_window": "—",
            "sprint_pg_calibration": "—",
            "sprint_scores": [],
            "sprint_axes": [],
            "pg_kvms": [],
            "pg_scores": [],
            "pg_hypothesis_parts": [],
        }
        print(f"⚠ {json_path} not found — rendering daily coverage only", file=sys.stderr)

    # Collect pre-retro frontmatter per person
    people = {}
    for pr_path in sorted(glob.glob(os.path.join(sprint_dir, "pre-retro", "*.md"))):
        name_lower = os.path.basename(pr_path).replace(".md", "")
        fm = parse_frontmatter(pr_path)
        if fm:
            people[name_lower] = fm

    coverage = compute_daily_coverage(sprint_dir)

    html_out = render(data, people, coverage=coverage)
    out_path = os.path.join(sprint_dir, "dashboard.html")
    with open(out_path, "w") as f:
        f.write(html_out)
    print(f"✓ wrote {out_path} ({len(html_out)} bytes, {len(people)} pre-retro, {len(coverage)} coverage days)")


if __name__ == "__main__":
    main()
