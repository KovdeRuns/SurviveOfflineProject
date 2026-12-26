#!/usr/bin/env python3
"""
SurviveOfflineProject — Zero-Dependency Offline Handbook Builder.

Compiles all end-user survival playbooks into a single, self-contained,
stress-readable, print-ready HTML handbook (dist/SurviveOfflineHandbook.html)
using only the Python standard library.

Features:
  - Excludes GitHub/contributor meta docs (README, ARCHITECTURE, etc.)
  - "What Do You Need Right Now?" plain-English emergency quick-jump grid
  - Instant offline keyword search + Battery-Saver Dark Mode toggle
  - Sticky sidebar navigation + clickable & printable A-Z Everyday Index
  - Automatic rewriting of internal .md links to working #chapter-XX anchors
  - Print-ready @media print layout (Ctrl+P -> Save as PDF / physical binder)

License: MIT
"""

from __future__ import annotations

import hashlib
import html
import re
import shutil
import struct
import zlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"
OUTPUT_FILE = DIST_DIR / "SurviveOfflineHandbook.html"
SITE_URL = "https://kovderuns.github.io/SurviveOfflineProject/"
EDITION_VERSION = "v1.0"
EDITION_STATUS = "Community Review Edition"
BUILD_DATE = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# Ordered for an ordinary person in a real crisis: action first, reference at the back.
CHAPTERS = [
    ("01", "First 72 Hours", "Emergency Triage", "01-emergency-first-72h/first-72-hours.md"),
    ("02", "Health, Water & Toilets", "Core Survival", "02-health-water-sanitation/water-health-sanitation.md"),
    ("03", "Pets, Livestock & Wildlife", "Animals & Ecology", "03-animals-and-ecosystems/animals-and-ecosystems.md"),
    ("04", "Panic, Withdrawal & Morale", "Mind & Culture", "04-mind-and-culture/digital-detox-and-pfa.md"),
    ("05", "Neighborhood Leadership", "Governance", "05-community-governance/crisis-councils.md"),
    ("06", "Barter, Comms & Transport", "Economy & Logistics", "05-community-governance/barter-and-comms.md"),
    ("07", "Long-Term Living & Salvage", "Months to Years", "06-long-term-continuity/ancient-wisdom-and-urban-mine.md"),
    ("08", "Pocket Sutras & Field Ratios", "Quick Reference", "07-bootstrap-kernel/survival-sutras-and-simulations.md"),
    ("09", "Tropical Monsoon & Flood", "Climate Pack", "regional-packs/tropical-monsoon.md"),
    ("10", "Sub-Zero Winter (-20°C+)", "Climate Pack", "regional-packs/sub-zero-winter.md"),
    ("11", "Extreme Heat (35–45°C+) & Arid", "Climate Pack", "regional-packs/arid-extreme-heat.md"),
    ("12", "Prepare Today (Before Day 0)", "Pre-Crisis", "00-prepare-before-day-0/before-day-0.md"),
    ("13", "Outage Tiers & Reconnection", "Appendix", "00-prepare-before-day-0/scenarios-and-tiers.md"),
]

# Plain-language A-Z Everyday Index (works on screen AND on printed paper!)
AZ_INDEX = [
    ("Accessibility & Elderly Check-Ins", "Ch. 01", "chapter-01"),
    ("Animal Bites & Rabies Washing", "Ch. 03", "chapter-03"),
    ("Anxiety & Panic Attacks (Breathing)", "Ch. 04", "chapter-04"),
    ("Bartering & Community Credits", "Ch. 06", "chapter-06"),
    ("Bicycles, Handcarts & Goods Transport", "Ch. 06", "chapter-06"),
    ("Blackout Lighting & Oil Lamps", "Ch. 07", "chapter-07"),
    ("Blanket / Haybox Cooking (Save Fuel)", "Ch. 07", "chapter-07"),
    ("Bleach Water Disinfection Ratio", "Ch. 02", "chapter-02"),
    ("Boiling Water (Safe Duration)", "Ch. 02", "chapter-02"),
    ("Bulletin Boards (Analog News)", "Ch. 06", "chapter-06"),
    ("Cats & Dogs (Safe vs. Toxic Foods)", "Ch. 03", "chapter-03"),
    ("Carbon Monoxide (CO) Winter Safety", "Ch. 10", "chapter-10"),
    ("Cash & Digital Payment Outage", "Ch. 06", "chapter-06"),
    ("Charcoal, Soap, Salt & Lime", "Ch. 07", "chapter-07"),
    ("Choking (Adults, Children & Infants)", "Ch. 02", "chapter-02"),
    ("Communications by Outage Tier (Matrix)", "Ch. 06", "chapter-06"),
    ("Cooking Ratios (Rice, Dal, Roti, Beans)", "Ch. 07", "chapter-07"),
    ("Cough, Congestion & Steam Inhalation", "Ch. 02", "chapter-02"),
    ("CPR (Hands-Only Resuscitation)", "Ch. 02", "chapter-02"),
    ("Dental & Minimal-Water Laundry Care", "Ch. 02", "chapter-02"),
    ("Diarrhea & Homemade ORS Formula", "Ch. 02", "chapter-02"),
    ("Dog / Animal Bites & Rabies Wash", "Ch. 02", "chapter-02"),
    ("Dopamine, Games & Offline Entertainment", "Ch. 04", "chapter-04"),
    ("Dust Storms & Arid Eye/Lung Protection", "Ch. 11", "chapter-11"),
    ("Electric Fencing Failure (Livestock)", "Ch. 03", "chapter-03"),
    ("Elevators & High-Rise Outages", "Ch. 01", "chapter-01"),
    ("Extreme Heatwaves (35–45°C+)", "Ch. 11", "chapter-11"),
    ("Fermentation (Zero-Fridge Food)", "Ch. 08", "chapter-08"),
    ("Fire Safety Without 911/Hydrants", "Ch. 01", "chapter-01"),
    ("Flood & Fire Paper Protection (3-2-1)", "Ch. 12", "chapter-12"),
    ("Floodwater & Leptospirosis Safety", "Ch. 09", "chapter-09"),
    ("Fractures & Emergency Splinting", "Ch. 02", "chapter-02"),
    ("Frostbite & Sub-Zero Micro-Shelter", "Ch. 10", "chapter-10"),
    ("Heatstroke & Passive Cooling (Zeer Pot)", "Ch. 11", "chapter-11"),
    ("Heirloom Seeds & Living Food", "Ch. 07", "chapter-07"),
    ("Home Remedies (Sore Throat, Nausea, Bites)", "Ch. 02", "chapter-02"),
    ("Hypothermia & Cold Exposure", "Ch. 02", "chapter-02"),
    ("Infant Formula & Cloth Diapers Offline", "Ch. 02", "chapter-02"),
    ("Insulin & Medicine Storage (No Fridge)", "Ch. 02", "chapter-02"),
    ("Leadership (5-Role Crisis Council)", "Ch. 05", "chapter-05"),
    ("Livestock & Working Animals", "Ch. 03", "chapter-03"),
    ("Menstrual Hygiene Without Stores", "Ch. 02", "chapter-02"),
    ("Minimum Viable Household Kit", "Ch. 08", "chapter-08"),
    ("Mosquitoes & Vector Control", "Ch. 09", "chapter-09"),
    ("Movies & Local Power-On Games", "Ch. 04", "chapter-04"),
    ("Pest-Proof Dry Grain Storage", "Ch. 07", "chapter-07"),
    ("Pet Stress, Escape & Indoor Toilets", "Ch. 03", "chapter-03"),
    ("Pipe Bursts & Winter Water Draining", "Ch. 10", "chapter-10"),
    ("Pocket Survival Sutras (8 Rules)", "Ch. 08", "chapter-08"),
    ("Radio & Written Runner Comms", "Ch. 06", "chapter-06"),
    ("Rainwater Harvesting (First-Flush)", "Ch. 09", "chapter-09"),
    ("Reconnecting Safely After Outage", "Ch. 13", "chapter-13"),
    ("Sanitation & Two-Bucket Toilets", "Ch. 02", "chapter-02"),
    ("Smart Locks & Electric Gates (Override)", "Ch. 01", "chapter-01"),
    ("Snow & Ice Melting for Drinking Water", "Ch. 10", "chapter-10"),
    ("Social Media Withdrawal", "Ch. 04", "chapter-04"),
    ("SODIS (Solar Water Disinfection)", "Ch. 02", "chapter-02"),
    ("Sore Throat (Salt Gargle, Ginger & Lemon)", "Ch. 02", "chapter-02"),
    ("Transportation, Fuel & Heavy Cargo", "Ch. 06", "chapter-06"),
    ("Window Color Signals (Green/Yellow/Red)", "Ch. 06", "chapter-06"),
    ("Wound Cleaning & Bleeding Control", "Ch. 02", "chapter-02"),
]

# Map filenames -> internal chapter anchor for clean cross-references
FILENAME_TO_ANCHOR: dict[str, str] = {}
for num, _, _, rel in CHAPTERS:
    FILENAME_TO_ANCHOR[Path(rel).name] = f"#chapter-{num}"


def rewrite_link(url: str) -> str:
    """Convert relative .md links into internal single-file #chapter-XX anchors."""
    clean = url.split("#")[0]
    fname = Path(clean).name
    if fname in FILENAME_TO_ANCHOR:
        return FILENAME_TO_ANCHOR[fname]
    return url


def render_inline(text: str) -> str:
    """Convert inline Markdown (code, bold, italic, links) to safe HTML."""
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{rewrite_link(m.group(2))}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def markdown_to_html(md_text: str, chapter_num: str) -> str:
    """Zero-dependency Markdown-to-HTML converter with Sutra & Alert styling."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    h2_count = 0

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append(f"<pre><code>{chr(10).join(code_lines)}</code></pre>")
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            out.append("<hr />")
            i += 1
            continue

        # Headings (shift chapter headings down 1 level so page has a single <h1>)
        m_heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m_heading:
            level = len(m_heading.group(1))
            heading_text = m_heading.group(2)
            html_level = min(level + 1, 6)
            if level == 1:
                out.append(f'<h2 class="chapter-title">{render_inline(heading_text)}</h2>')
            elif level == 2:
                h2_count += 1
                sec_id = f"ch-{chapter_num}-sec-{h2_count}"
                out.append(f'<h3 id="{sec_id}">{render_inline(heading_text)}</h3>')
            elif level == 3:
                h2_count += 1
                sub_id = f"ch-{chapter_num}-sub-{h2_count}"
                out.append(f'<h4 id="{sub_id}">{render_inline(heading_text)}</h4>')
            else:
                out.append(f"<h{html_level}>{render_inline(heading_text)}</h{html_level}>")
            i += 1
            continue

        # Blockquote / Alert / Sutra
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            bq_class = "callout"
            while i < n and lines[i].strip().startswith(">"):
                content = lines[i].strip()[1:].strip()
                m_alert = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$", content)
                if m_alert:
                    bq_class = f"callout alert-{m_alert.group(1).lower()}"
                    bq_lines.append(f'<span class="alert-label">{m_alert.group(1)}</span>')
                elif content.startswith("**Survival Sutra:**"):
                    bq_class = "callout sutra-box"
                    bq_lines.append(render_inline(content))
                elif content:
                    bq_lines.append(render_inline(content))
                i += 1
            out.append(f'<blockquote class="{bq_class}">{"<br />".join(bq_lines)}</blockquote>')
            continue

        # Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:|-]+\|?$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                tds = "".join(f"<td>{render_inline(c)}</td>" for c in r)
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead>'
                f"<tbody>{''.join(tbody_rows)}</tbody></table></div>"
            )
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                if item_text.startswith("[ ] "):
                    items.append(
                        f'<li class="task"><label><input type="checkbox" class="task-cb" /> '
                        f'<span>{render_inline(item_text[4:])}</span></label></li>'
                    )
                elif item_text.startswith(("[x] ", "[X] ")):
                    items.append(
                        f'<li class="task"><label><input type="checkbox" class="task-cb" checked /> '
                        f'<span>{render_inline(item_text[4:])}</span></label></li>'
                    )
                else:
                    items.append(f"<li>{render_inline(item_text)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Ordered list (supports indented continuation lines & nested sub-bullets;
        # detects Pocket Sutra card in Chapter 08)
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            base_indent = len(lines[i]) - len(lines[i].lstrip())
            while (
                i < n
                and lines[i].strip()
                and (len(lines[i]) - len(lines[i].lstrip())) == base_indent
                and re.match(r"^\d+\.\s+", lines[i].strip())
            ):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                parts = [render_inline(item_text)]
                i += 1
                while i < n and lines[i].strip() and (len(lines[i]) - len(lines[i].lstrip())) > base_indent:
                    sub = lines[i].strip()
                    if re.match(r"^[-*]\s+", sub):
                        sub_items: list[str] = []
                        while (
                            i < n
                            and lines[i].strip()
                            and (len(lines[i]) - len(lines[i].lstrip())) > base_indent
                            and re.match(r"^[-*]\s+", lines[i].strip())
                        ):
                            sub_text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                            sub_items.append(f"<li>{render_inline(sub_text)}</li>")
                            i += 1
                        parts.append(f"<ul>{''.join(sub_items)}</ul>")
                    else:
                        parts.append(f"<br />{render_inline(sub)}")
                        i += 1
                items.append(f"<li>{''.join(parts)}</li>")
            list_class = ' class="sutra-card"' if (chapter_num == "08" and len(items) == 8) else ""
            out.append(f"<ol{list_class}>{''.join(items)}</ol>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "```", "---", "***"))
            and not re.match(r"^[-*]\s+", lines[i].strip())
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def build() -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    sidebar_items: list[str] = []
    print_toc_items: list[str] = []
    sections: list[str] = []

    sidebar_groups = {
        "01": "Emergency & Care",
        "04": "Mind & Community",
        "07": "Living & Reference",
        "09": "Climate & Regional Packs",
        "12": "Prepare & Appendix",
    }

    for num, short_title, category, rel_path in CHAPTERS:
        full_path = ROOT / rel_path
        if not full_path.exists():
            continue
        raw = full_path.read_text(encoding="utf-8")
        anchor = f"chapter-{num}"
        if num in sidebar_groups:
            sidebar_items.append(
                f'<li class="nav-group-label">{html.escape(sidebar_groups[num])}</li>'
            )
        sidebar_items.append(
            f'<li><a href="#{anchor}" class="nav-link">'
            f'<span class="ch-num">{num}</span>'
            f'<span class="ch-meta"><strong>{html.escape(short_title)}</strong>'
            f'<small>{html.escape(category)}</small></span></a></li>'
        )
        print_toc_items.append(
            f'<div class="print-toc-row">'
            f'<span class="print-toc-num">CH {num}</span>'
            f'<span class="print-toc-title"><strong>{html.escape(short_title)}</strong> — {html.escape(category)}</span>'
            f'</div>'
        )
        body_html = markdown_to_html(raw, num)
        sections.append(
            f'<section id="{anchor}" class="chapter" data-ch="{num}" data-title="{html.escape(short_title)}">\n'
            f'  <div class="chapter-head-row">\n'
            f'    <div class="chapter-kicker">CHAPTER {num} &middot; {html.escape(category.upper())}</div>\n'
            f'    <span class="print-tab">CH {num}</span>\n'
            f'  </div>\n'
            f"{body_html}\n"
            f"</section>"
        )

    az_html_items = []
    for term, ch_label, anchor in sorted(AZ_INDEX, key=lambda x: x[0].lower()):
        az_html_items.append(
            f'<a class="az-item" href="#{anchor}">'
            f'<span class="az-term">{html.escape(term)}</span>'
            f'<span class="az-ch">{html.escape(ch_label)}</span></a>'
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#b45309" />
  <meta name="description" content="100% offline, print-ready survival handbook for Internet and power blackouts: water, sanitation, first aid, animal care, mental health, and neighborhood resilience." />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="SurviveOffline — Field Survival Handbook" />
  <meta property="og:description" content="100% offline, print-ready survival handbook for Internet and power blackouts: water, sanitation, first aid, animal care, mental health, and neighborhood resilience." />
  <meta property="og:url" content="{SITE_URL}" />
  <meta property="og:image" content="{SITE_URL}og-image.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="SurviveOffline Field Handbook — 100% Offline, Zero-Grid Survival Guide" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="SurviveOffline — Field Survival Handbook" />
  <meta name="twitter:description" content="100% offline, print-ready survival handbook for Internet and power blackouts: water, sanitation, first aid, animal care, mental health, and neighborhood resilience." />
  <meta name="twitter:image" content="{SITE_URL}og-image.png" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="SurviveOffline" />
  <link rel="manifest" href="manifest.json" />
  <link rel="icon" type="image/svg+xml" href="icon.svg" />
  <link rel="icon" type="image/png" sizes="192x192" href="icon-192.png" />
  <link rel="apple-touch-icon" sizes="192x192" href="icon-192.png" />
  <title>SurviveOffline — Field Survival Handbook</title>
  <style>
    :root {{
      --bg: #fafaf7;
      --surface: #ffffff;
      --surface-soft: #f2f1ec;
      --fg: #181a1c;
      --muted: #57606a;
      --border: #dcdad3;
      --accent: #b45309;
      --accent-soft: #fef3c7;
      --link: #0f4c81;
      --warn-bg: #fff8dc;
      --warn-border: #d97706;
      --caution-bg: #fef2f2;
      --caution-border: #dc2626;
      --sutra-bg: #eef5f9;
      --sutra-border: #0f4c81;
      --sidebar-w: 280px;
    }}
    body.dark {{
      --bg: #000000;
      --surface: #0b0d10;
      --surface-soft: #14181e;
      --fg: #e6edf3;
      --muted: #9aa4b0;
      --border: #2a3038;
      --accent: #f59e0b;
      --accent-soft: #2e2410;
      --link: #58a6ff;
      --warn-bg: #261e09;
      --warn-border: #f59e0b;
      --caution-bg: #2a1013;
      --caution-border: #f85149;
      --sutra-bg: #0f1d2b;
      --sutra-border: #58a6ff;
    }}
    .skip-link {{
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--accent);
      color: #000;
      padding: 0.65rem 1rem;
      font-weight: 700;
      z-index: 100;
      text-decoration: none;
    }}
    .skip-link:focus {{
      left: 0.5rem;
      top: 0.5rem;
      border-radius: 6px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--fg);
      line-height: 1.62;
      overflow-x: clip;
    }}

    /* Layout */
    .layout {{
      display: flex;
      min-height: 100vh;
    }}
    aside.sidebar {{
      width: var(--sidebar-w);
      position: fixed;
      top: 0;
      left: 0;
      bottom: 0;
      background: var(--surface);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      z-index: 20;
    }}
    .brand {{
      padding: 1.1rem 1.15rem 0.85rem;
      border-bottom: 1px solid var(--border);
    }}
    .brand-title {{
      font-weight: 800;
      font-size: 1.05rem;
      letter-spacing: 0.02em;
      display: flex;
      align-items: center;
      gap: 0.45rem;
    }}
    .brand-sub {{
      font-size: 0.78rem;
      color: var(--muted);
      margin-top: 0.2rem;
    }}
    .tools {{
      padding: 0.75rem 1rem;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }}
    .search-input {{
      width: 100%;
      padding: 0.5rem 0.7rem;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--bg);
      color: var(--fg);
      font-size: 0.88rem;
    }}
    .search-input:focus {{ outline: 2px solid var(--accent); border-color: transparent; }}
    .btn-row {{
      display: flex;
      gap: 0.45rem;
    }}
    .btn {{
      flex: 1;
      padding: 0.42rem 0.55rem;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--surface-soft);
      color: var(--fg);
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn:hover {{ border-color: var(--accent); }}
    .nav-scroll {{
      overflow-y: auto;
      flex: 1;
      padding: 0.5rem 0.6rem 1.25rem;
    }}
    .nav-list {{
      list-style: none;
      margin: 0;
      padding: 0;
    }}
    .nav-group-label {{
      font-size: 0.68rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      padding: 0.7rem 0.55rem 0.25rem;
    }}
    .nav-group-label:first-child {{ padding-top: 0.2rem; }}
    .nav-link {{
      display: flex;
      align-items: center;
      gap: 0.65rem;
      padding: 0.48rem 0.55rem;
      border-radius: 7px;
      text-decoration: none;
      color: var(--fg);
      margin-bottom: 0.15rem;
    }}
    .nav-link:hover {{ background: var(--surface-soft); }}
    .ch-num {{
      font-size: 0.75rem;
      font-weight: 800;
      width: 26px;
      height: 26px;
      border-radius: 6px;
      background: var(--surface-soft);
      border: 1px solid var(--border);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      color: var(--accent);
    }}
    .ch-meta {{
      display: flex;
      flex-direction: column;
      line-height: 1.2;
    }}
    .ch-meta strong {{ font-size: 0.84rem; }}
    .ch-meta small {{ font-size: 0.72rem; color: var(--muted); }}

    /* Main content */
    main.content {{
      margin-left: var(--sidebar-w);
      flex: 1;
      min-width: 0;
      width: 100%;
      padding: 2rem 2.25rem 4.5rem;
      max-width: 980px;
    }}
    section.chapter, section.az-index, h3[id], h4[id], #main-content {{
      scroll-margin-top: 20px;
    }}
    section.chapter, .hero, section.az-index, blockquote.callout {{
      overflow-wrap: break-word;
    }}
    code, a {{
      overflow-wrap: anywhere;
    }}

    /* Mobile top bar */
    .mobile-bar {{
      display: none;
      flex-direction: column;
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 0.6rem 0.9rem;
      align-items: stretch;
      justify-content: space-between;
    }}

    /* Cover & Emergency Quick-Jump */
    .hero {{
      background: var(--surface);
      border: 2px solid var(--fg);
      border-radius: 10px;
      padding: 1.75rem 2rem;
      margin-bottom: 1.75rem;
    }}
    .hero-tag {{
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      background: var(--accent-soft);
      color: var(--accent);
      padding: 0.25rem 0.6rem;
      border-radius: 4px;
      margin-bottom: 0.6rem;
    }}
    .hero h1 {{
      margin: 0 0 0.5rem;
      font-size: 2rem;
      line-height: 1.15;
    }}
    .hero p {{
      margin: 0.35rem 0;
      color: var(--muted);
      font-size: 0.96rem;
    }}

    .quick-grid-title {{
      font-size: 0.82rem;
      font-weight: 800;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--muted);
      margin: 0 0 0.75rem;
    }}
    .quick-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(195px, 1fr));
      gap: 0.75rem;
      margin-bottom: 2.25rem;
    }}
    .quick-card {{
      display: block;
      text-decoration: none;
      color: var(--fg);
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--accent);
      border-radius: 8px;
      padding: 0.85rem 0.95rem;
      transition: transform 0.12s ease, border-color 0.12s ease;
    }}
    .quick-card:hover {{
      transform: translateY(-2px);
      border-color: var(--accent);
    }}
    .quick-card strong {{
      display: block;
      font-size: 0.94rem;
      margin-bottom: 0.2rem;
    }}
    .quick-card span {{
      font-size: 0.78rem;
      color: var(--muted);
    }}
    .quick-card.urgent {{ border-left-color: var(--caution-border); }}

    /* Search results banner */
    #searchStatus {{
      display: none;
      margin-bottom: 1.25rem;
      padding: 0.75rem 1rem;
      background: var(--accent-soft);
      border: 1px solid var(--accent);
      border-radius: 8px;
      font-size: 0.9rem;
    }}

    /* Chapters */
    section.chapter {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1.85rem 2rem;
      margin-bottom: 2rem;
    }}
    .chapter-kicker {{
      font-size: 0.74rem;
      font-weight: 800;
      letter-spacing: 0.09em;
      color: var(--accent);
      margin-bottom: 0.35rem;
    }}
    section.chapter h2.chapter-title, section.az-index h2.chapter-title {{
      margin-top: 0;
      font-size: 1.65rem;
      line-height: 1.2;
      padding-bottom: 0.5rem;
      border-bottom: 2px solid var(--border);
    }}
    section.chapter h3 {{
      font-size: 1.22rem;
      margin-top: 1.65rem;
      padding-bottom: 0.25rem;
      border-bottom: 1px solid var(--border);
    }}
    section.chapter h4 {{ font-size: 1.04rem; margin-top: 1.2rem; }}
    a {{ color: var(--link); }}
    blockquote.callout {{
      margin: 1rem 0;
      padding: 0.85rem 1.05rem;
      border-left: 4px solid var(--sutra-border);
      background: var(--sutra-bg);
      border-radius: 0 6px 6px 0;
    }}
    blockquote.alert-warning {{
      background: var(--warn-bg);
      border-left-color: var(--warn-border);
    }}
    blockquote.alert-caution {{
      background: var(--caution-bg);
      border-left-color: var(--caution-border);
    }}
    .alert-label {{
      display: inline-block;
      font-size: 0.74rem;
      font-weight: 800;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 0.2rem;
    }}
    .table-wrap {{ max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 1rem 0; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }}
    th, td {{
      border: 1px solid var(--border);
      padding: 0.5rem 0.65rem;
      text-align: left;
      vertical-align: top;
    }}
    th {{ background: var(--surface-soft); font-weight: 700; }}
    ul, ol {{ padding-left: 1.35rem; }}
    li {{ margin-bottom: 0.32rem; }}
    ul li.task {{ list-style: none; margin-left: -1.35rem; }}
    ul li.task label {{ display: flex; align-items: flex-start; gap: 0.5rem; cursor: pointer; }}
    ul li.task input.task-cb {{ margin-top: 0.28rem; width: 1rem; height: 1rem; accent-color: var(--accent); flex-shrink: 0; }}
    ul li.task input.task-cb:checked + span {{ text-decoration: line-through; color: var(--muted); }}
    footer.handbook-footer {{
      margin-top: 2rem;
      padding: 1.25rem 1.5rem;
      background: var(--surface-soft);
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.82rem;
      color: var(--muted);
    }}
    footer.handbook-footer p {{ margin: 0.35rem 0; }}
    ol.sutra-card {{
      border: 2px dashed var(--fg);
      border-radius: 8px;
      padding: 1.1rem 1.4rem 1.1rem 2.2rem;
      background: var(--bg);
    }}
    pre {{
      background: var(--surface-soft);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0.8rem;
      overflow-x: auto;
      font-size: 0.85rem;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.88em;
    }}
    hr {{ border: none; border-top: 1px solid var(--border); margin: 1.35rem 0; }}

    /* A-Z Everyday Index */
    section.az-index {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1.75rem 2rem;
    }}
    .az-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
      gap: 0.45rem 1.1rem;
      margin-top: 1rem;
    }}
    .az-item {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.5rem;
      padding: 0.32rem 0.4rem;
      border-bottom: 1px dotted var(--border);
      text-decoration: none;
      color: var(--fg);
      font-size: 0.88rem;
    }}
    .az-item:hover {{ background: var(--surface-soft); }}
    .az-ch {{
      font-weight: 700;
      font-size: 0.78rem;
      color: var(--accent);
      white-space: nowrap;
    }}

    /* Drawer backdrop & mobile close button */
    .drawer-backdrop {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.48);
      z-index: 45;
    }}
    .drawer-backdrop.open {{ display: block; }}
    .drawer-close {{
      display: none;
      flex: 0 0 auto;
      padding: 0.3rem 0.6rem;
    }}
    .brand-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }}
    .mobile-search-results {{
      display: none;
      margin-top: 0.45rem;
      padding: 0.55rem 0.65rem;
      background: var(--accent-soft);
      border: 1px solid var(--accent);
      border-radius: 6px;
      font-size: 0.82rem;
      max-height: 32vh;
      overflow-y: auto;
    }}

    /* Responsive mobile */
    @media (max-width: 860px) {{
      .mobile-bar {{ display: flex; }}
      .drawer-close {{ display: inline-block; }}
      aside.sidebar {{
        z-index: 50;
        transform: translateX(-100%);
        transition: transform 0.2s ease;
        width: 84%;
        max-width: 310px;
      }}
      aside.sidebar.open {{ transform: translateX(0); box-shadow: 4px 0 24px rgba(0,0,0,0.3); }}
      aside.sidebar .tools .search-input {{ display: none; }}
      .search-input {{ font-size: 16px; }}
      main.content {{ margin-left: 0; padding: 0.9rem 0.85rem 4.75rem; }}
      section.chapter, .hero, section.az-index {{ padding: 1.05rem 0.95rem; margin-bottom: 1.25rem; }}
      section.chapter, section.az-index, h3[id], h4[id], #main-content {{ scroll-margin-top: 124px; }}
      .quick-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.55rem;
        margin-bottom: 1.5rem;
      }}
      .quick-card {{ padding: 0.65rem 0.7rem; }}
      .quick-card strong {{ font-size: 0.85rem; line-height: 1.25; }}
      .quick-card span {{ font-size: 0.74rem; line-height: 1.3; }}
      .az-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .hero h1 {{ font-size: 1.45rem; }}
      .hero-tag {{ font-size: 0.68rem; }}
      section.chapter h2.chapter-title, section.az-index h2.chapter-title {{ font-size: 1.32rem; }}
      section.chapter h3 {{ font-size: 1.1rem; }}
      th, td {{ font-size: 0.82rem; padding: 0.42rem 0.48rem; }}
      ol.sutra-card {{ padding: 0.9rem 0.95rem 0.9rem 1.75rem; }}
      footer.handbook-footer {{ padding: 1rem; }}
    }}
    @media (max-width: 340px) {{
      .quick-grid {{ grid-template-columns: 1fr; }}
    }}

    .edition-note {{
      margin-top: 0.9rem;
      padding: 0.7rem 0.9rem;
      border-radius: 8px;
      background: var(--surface-soft);
      border: 1px dashed var(--border);
      font-size: 0.88rem;
      color: var(--muted);
    }}
    .edition-note strong {{ color: var(--fg); }}
    .quick-card .qc-ch {{
      display: inline-block;
      margin-top: 0.3rem;
      font-size: 0.72rem;
      font-weight: 700;
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .chapter-head-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }}
    .print-tab {{
      display: none;
    }}
    .print-toc {{
      display: none;
    }}
    .search-hits {{
      margin-top: 0.55rem;
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
    }}
    .search-hit-chip {{
      display: inline-block;
      padding: 0.25rem 0.55rem;
      border-radius: 6px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--link);
      font-size: 0.8rem;
      font-weight: 600;
      text-decoration: none;
    }}
    .search-hit-chip:hover {{ border-color: var(--accent); }}
    .fab-top {{
      position: fixed;
      right: 0.9rem;
      bottom: max(1rem, env(safe-area-inset-bottom));
      z-index: 35;
      padding: 0.55rem 0.85rem;
      border-radius: 999px;
      background: var(--accent);
      color: #fff;
      font-size: 0.8rem;
      font-weight: 700;
      text-decoration: none;
      box-shadow: 0 4px 14px rgba(0,0,0,0.22);
    }}
    .fab-top:hover {{ opacity: 0.92; }}
    .mobile-bar-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
    }}
    .mobile-search-wrap {{
      width: 100%;
      margin-top: 0.45rem;
    }}

    /* Clean Print / PDF Mode */
    @page {{
      margin: 14mm 12mm 16mm;
      @bottom-center {{
        content: "SurviveOffline {EDITION_VERSION} ({EDITION_STATUS}) • Built {BUILD_DATE} • Verify latest: kovderuns.github.io/SurviveOfflineProject";
        font-size: 7.5pt;
        color: #555;
      }}
    }}
    @media print {{
      .print-toc {{
        display: block;
        margin: 0.9rem 0 1rem;
        padding: 0.75rem 0.9rem;
        border: 1px solid #888;
        border-radius: 6px;
        page-break-inside: avoid;
      }}
      .print-toc-heading {{
        font-size: 0.82rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 0 0 0.45rem;
      }}
      .print-toc-grid {{
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.25rem 1rem;
        font-size: 8.5pt;
      }}
      .print-toc-row {{
        display: flex;
        gap: 0.4rem;
        align-items: baseline;
      }}
      .print-toc-num {{
        font-weight: 800;
        min-width: 34px;
      }}
      .print-tab {{
        display: inline-block;
        padding: 0.15rem 0.55rem;
        border: 2px solid #000;
        font-size: 9pt;
        font-weight: 900;
        letter-spacing: 0.06em;
      }}
      body, body.dark {{
        --bg: #fff;
        --surface: #fff;
        --surface-soft: #f5f5f5;
        --fg: #000;
        --muted: #333;
        --border: #bbb;
        --accent: #000;
        --accent-soft: #eee;
        --link: #000;
        --warn-bg: #f8f8f8;
        --warn-border: #333;
        --caution-bg: #f4f4f4;
        --caution-border: #000;
        --sutra-bg: #f6f6f6;
        --sutra-border: #000;
        font-size: 10pt;
      }}
      aside.sidebar, .mobile-bar, #searchStatus, .no-print {{ display: none !important; }}
      main.content {{ margin-left: 0; max-width: none; padding: 0; }}
      section.chapter, section.az-index {{
        border: none;
        padding: 0;
        page-break-before: always;
      }}
      .hero {{ page-break-after: avoid; }}
      blockquote, table, ol.sutra-card {{ page-break-inside: avoid; }}
      a {{ text-decoration: none; color: #000; }}
    }}
  </style>
</head>
<body>
  <a class="skip-link no-print" href="#main-content">Skip to main content</a>
  <div class="mobile-bar no-print">
    <div class="mobile-bar-top">
      <strong>SurviveOffline</strong>
      <div style="display:flex;gap:0.4rem;">
        <button class="btn" id="mobileThemeBtn" onclick="toggleTheme()">Dark</button>
        <button class="btn" onclick="openDrawer()">Menu</button>
      </div>
    </div>
    <div class="mobile-search-wrap">
      <input id="mobileSearchBox" class="search-input" type="search" placeholder="Search: water, throat, rice, fence, games..." aria-label="Search handbook on mobile" />
    </div>
    <div id="mobileSearchResults" class="mobile-search-results"></div>
  </div>
  <div id="drawerBackdrop" class="drawer-backdrop no-print" onclick="closeDrawer()"></div>
  <a class="fab-top no-print" href="#main-content" aria-label="Jump to top and quick actions">&uarr; Top / Urgent</a>

  <div class="layout">
    <aside id="sidebar" class="sidebar no-print">
      <div class="brand">
        <div class="brand-row">
          <div class="brand-title">SurviveOffline Handbook</div>
          <button class="btn drawer-close" onclick="closeDrawer()" aria-label="Close menu">&times; Close</button>
        </div>
        <div class="brand-sub">Offline &amp; Print-Ready Field Guide</div>
      </div>
      <div class="tools">
        <input id="searchBox" class="search-input" type="search" placeholder="Search: water, bleach, dog, panic..." aria-label="Search handbook" />
        <div class="btn-row">
          <button class="btn" onclick="toggleTheme()" id="themeBtn">Battery Dark</button>
          <button class="btn" onclick="window.print()">Print / PDF</button>
        </div>
      </div>
      <div class="nav-scroll">
        <ul class="nav-list">
          {''.join(sidebar_items)}
          <li>
            <a href="#az-index" class="nav-link">
              <span class="ch-num">AZ</span>
              <span class="ch-meta"><strong>A–Z Everyday Index</strong><small>Find any topic fast</small></span>
            </a>
          </li>
        </ul>
      </div>
    </aside>

    <main id="main-content" class="content">
      <header class="hero">
        <span class="hero-tag">100% Offline &middot; Zero-Grid Ready &middot; {EDITION_VERSION} ({EDITION_STATUS})</span>
        <h1>SurviveOffline Field Handbook</h1>
        <p>Plain-language survival, health, animal care, mental health, and community resilience guidelines for Internet and power blackouts.</p>
        <p><strong>How to use:</strong> Tap a quick-action card below, type a keyword in Search, or jump to the <strong>A–Z Everyday Index</strong> at the back. Open once and tap <strong>Add to Home Screen</strong> so it works in Airplane Mode and auto-updates while you're online.</p>
        <div class="edition-note">
          <strong>{EDITION_VERSION} — {EDITION_STATUS}</strong> &middot; Built {BUILD_DATE} &middot; Build <code>__BUILD_HASH__</code><br />
          This handbook is actively open for peer review by medics, vets, engineers, and local communities. If printing a paper backup now, consider printing just the <strong>Pocket Memory Card (Ch. 08)</strong> or using a <strong>3-ring binder</strong> so you only replace updated chapters as newer reviewed editions ship. Always verify the latest version at <code>kovderuns.github.io/SurviveOfflineProject</code>.
        </div>
      </header>

      <div class="quick-grid-title">What Do You Need Right Now?</div>
      <div class="quick-grid">
        <a class="quick-card urgent" href="#chapter-01">
          <strong>Power / Net Just Died</strong>
          <span>Hour-by-hour first 72h &amp; smart-lock check</span>
          <span class="qc-ch">&rarr; Ch. 01</span>
        </a>
        <a class="quick-card urgent" href="#chapter-02">
          <strong>Safe Water, First Aid &amp; Remedies</strong>
          <span>Boiling, bleach, ORS, sore throat &amp; hygiene</span>
          <span class="qc-ch">&rarr; Ch. 02</span>
        </a>
        <a class="quick-card urgent" href="#chapter-04">
          <strong>Panic, Withdrawal &amp; Games</strong>
          <span>Breathing reset &amp; family play (power on/off)</span>
          <span class="qc-ch">&rarr; Ch. 04</span>
        </a>
        <a class="quick-card" href="#chapter-03">
          <strong>Pets, Livestock &amp; Dead Fences</strong>
          <span>Pet stress, safe food &amp; zero-power kraals</span>
          <span class="qc-ch">&rarr; Ch. 03</span>
        </a>
        <a class="quick-card" href="#chapter-07">
          <strong>No-Recipe Cooking &amp; Storage</strong>
          <span>Rice/dal/roti ratios, haybox &amp; oil lamps</span>
          <span class="qc-ch">&rarr; Ch. 07</span>
        </a>
        <a class="quick-card" href="#chapter-06">
          <strong>No Phones / Bartering</strong>
          <span>Bulletin boards, runners &amp; trade</span>
          <span class="qc-ch">&rarr; Ch. 06</span>
        </a>
        <a class="quick-card" href="#chapter-08">
          <strong>Pocket Memory Card</strong>
          <span>8 Survival Sutras, ORS &amp; cooking ratios</span>
          <span class="qc-ch">&rarr; Ch. 08</span>
        </a>
        <a class="quick-card" href="#az-index">
          <strong>A–Z Everyday Index</strong>
          <span>Look up any topic in 5 seconds</span>
          <span class="qc-ch">&rarr; Back Index</span>
        </a>
      </div>

      <div class="print-toc">
        <div class="print-toc-heading">Printed Binder Map &middot; Table of Contents</div>
        <div class="print-toc-grid">
          {''.join(print_toc_items)}
          <div class="print-toc-row"><span class="print-toc-num">A–Z</span><span class="print-toc-title"><strong>A–Z Everyday Emergency Index</strong> — Back of Binder</span></div>
        </div>
      </div>

      <div id="searchStatus" class="no-print"></div>

      {''.join(sections)}

      <section id="az-index" class="az-index">
        <div class="chapter-kicker">QUICK LOOKUP &middot; DIGITAL &amp; PRINT</div>
        <h2 class="chapter-title">A–Z Everyday Emergency Index</h2>
        <p>Use this index on screen or in a printed binder to jump straight to common topics without reading cover-to-cover.</p>
        <div class="az-grid">
          {''.join(az_html_items)}
        </div>
      </section>

      <footer class="handbook-footer">
        <p><strong>Safety &amp; Medical Disclaimer:</strong> This handbook is an open-source educational and disaster-preparedness reference. It is <strong>not</strong> a substitute for licensed medical, veterinary, engineering, or emergency services when those services are available. Always verify local regulations and consult qualified professionals before a crisis.</p>
        <p><strong>v1.0 Scope Note:</strong> Covers immediate outage stabilization, water/sanitation, austere first aid (bleeding, burns, CPR, choking, bites, fractures, hypothermia, ORS), everyday home remedies, pet/livestock care, mental health, no-recipe cooking, comms/transport, and climate packs (Monsoon, Sub-Zero Winter, Extreme Heat). For childbirth, advanced trauma, or clinical emergencies, pair this binder with local Red Cross or Hesperian Health Guides manuals.</p>
        <p><strong>License &amp; Sharing (CC BY-SA 4.0):</strong> SurviveOfflineProject documentation is freely licensed under <em>Creative Commons Attribution-ShareAlike 4.0 International</em> (build scripts under MIT). You are encouraged to print, mirror, translate, and share this handbook offline with attribution. Edition: <strong>{EDITION_VERSION} ({EDITION_STATUS})</strong> &middot; Built {BUILD_DATE} &middot; Build ID: <code>__BUILD_HASH__</code>.</p>
      </footer>
    </main>
  </div>

  <script>
    function applyTheme(isDark) {{
      document.body.classList.toggle('dark', isDark);
      const btn = document.getElementById('themeBtn');
      if (btn) btn.textContent = isDark ? 'Light Mode' : 'OLED Dark';
      const mBtn = document.getElementById('mobileThemeBtn');
      if (mBtn) mBtn.textContent = isDark ? 'Light' : 'Dark';
    }}
    function toggleTheme() {{
      const next = !document.body.classList.contains('dark');
      applyTheme(next);
      try {{ localStorage.setItem('survive-offline-theme', next ? 'dark' : 'light'); }} catch (e) {{}}
    }}
    try {{
      if (localStorage.getItem('survive-offline-theme') === 'dark') applyTheme(true);
    }} catch (e) {{}}

    function openDrawer() {{
      document.getElementById('sidebar').classList.add('open');
      const bd = document.getElementById('drawerBackdrop');
      if (bd) bd.classList.add('open');
    }}
    function closeDrawer() {{
      document.getElementById('sidebar').classList.remove('open');
      const bd = document.getElementById('drawerBackdrop');
      if (bd) bd.classList.remove('open');
    }}

    // Close mobile drawer when clicking a nav link or pressing Escape
    document.querySelectorAll('.nav-link').forEach(link => {{
      link.addEventListener('click', closeDrawer);
    }});
    document.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') closeDrawer();
    }});

    // Persist checklist progress locally using stable label-based keys (100% offline)
    document.querySelectorAll('input.task-cb').forEach((cb, idx) => {{
      const label = (cb.parentElement ? cb.parentElement.textContent : '').trim().slice(0, 64).toLowerCase().replace(/[^a-z0-9]+/g, '-');
      const key = 'survive-offline-task-' + (label || idx);
      try {{
        if (localStorage.getItem(key) === '1') cb.checked = true;
        cb.addEventListener('change', () => {{
          localStorage.setItem(key, cb.checked ? '1' : '0');
        }});
      }} catch (e) {{}}
    }});

    // Instant multi-word (token AND) offline search across chapters & jump-to-heading chips
    const searchBox = document.getElementById('searchBox');
    const mobileSearchBox = document.getElementById('mobileSearchBox');
    const searchStatus = document.getElementById('searchStatus');
    const mobileSearchResults = document.getElementById('mobileSearchResults');
    const chapters = Array.from(document.querySelectorAll('section.chapter'));

    function runSearch(raw) {{
      const q = raw.trim();
      const tokens = q.toLowerCase().split(/\\s+/).filter(Boolean);
      if (!tokens.length) {{
        chapters.forEach(ch => ch.style.display = '');
        searchStatus.style.display = 'none';
        if (mobileSearchResults) mobileSearchResults.style.display = 'none';
        return;
      }}
      let matches = 0;
      const jumpLinks = [];
      chapters.forEach(ch => {{
        const text = ch.textContent.toLowerCase();
        const hit = tokens.every(tok => text.includes(tok));
        ch.style.display = hit ? '' : 'none';
        if (hit) {{
          matches++;
          const chNum = ch.getAttribute('data-ch') || '';
          const headings = Array.from(ch.querySelectorAll('h3[id], h4[id]'));
          let addedHeading = false;
          headings.forEach(h => {{
            if (tokens.some(tok => h.textContent.toLowerCase().includes(tok))) {{
              jumpLinks.push(`<a class="search-hit-chip" href="#${{h.id}}" onclick="hideMobileResults()">Ch.${{chNum}}: ${{h.textContent.replace(/</g, '&lt;')}}</a>`);
              addedHeading = true;
            }}
          }});
          if (!addedHeading) {{
            const title = (ch.getAttribute('data-title') || ch.id).replace(/</g, '&lt;');
            jumpLinks.push(`<a class="search-hit-chip" href="#${{ch.id}}" onclick="hideMobileResults()">Ch.${{chNum}}: ${{title}}</a>`);
          }}
        }}
      }});
      const safeQ = q.replace(/</g, '&lt;').replace(/>/g, '&gt;');
      const resultHtml = matches > 0
        ? `<div>Found <strong>${{matches}}</strong> chapter(s) matching "<strong>${{safeQ}}</strong>". <a href="#" onclick="clearSearch();return false;">Clear</a></div><div class="search-hits">${{jumpLinks.slice(0, 12).join('')}}</div>`
        : `No chapters matched "<strong>${{safeQ}}</strong>". Try the <a href="#az-index" onclick="clearSearch();">A–Z Index</a>.`;
      searchStatus.style.display = 'block';
      searchStatus.innerHTML = resultHtml;
      if (mobileSearchResults) {{
        mobileSearchResults.style.display = 'block';
        mobileSearchResults.innerHTML = resultHtml;
      }}
    }}

    function hideMobileResults() {{
      if (mobileSearchResults) mobileSearchResults.style.display = 'none';
    }}

    function clearSearch() {{
      if (searchBox) searchBox.value = '';
      if (mobileSearchBox) mobileSearchBox.value = '';
      runSearch('');
    }}

    if (searchBox) {{
      searchBox.addEventListener('input', () => {{
        if (mobileSearchBox) mobileSearchBox.value = searchBox.value;
        runSearch(searchBox.value);
      }});
    }}
    if (mobileSearchBox) {{
      mobileSearchBox.addEventListener('input', () => {{
        if (searchBox) searchBox.value = mobileSearchBox.value;
        runSearch(mobileSearchBox.value);
      }});
    }}

    // Register Offline PWA Service Worker (activates over HTTPS / localhost; silent over file://)
    if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) {{
      window.addEventListener('load', () => {{
        navigator.serviceWorker.register('./sw.js').catch(() => {{}});
      }});
    }}
  </script>
</body>
</html>
"""
    build_hash = hashlib.sha256(page.encode("utf-8")).hexdigest()[:8]
    page = page.replace("__BUILD_HASH__", build_hash)
    OUTPUT_FILE.write_text(page, encoding="utf-8")
    (DIST_DIR / "index.html").write_text(page, encoding="utf-8")
    write_pwa_assets(build_hash)
    return OUTPUT_FILE


def make_compass_png(size: int) -> bytes:
    """Generate a clean compass/shield PNG icon using only Python stdlib (zlib + struct)."""
    bg = (24, 26, 28, 255)
    amber = (245, 158, 11, 255)
    cream = (254, 243, 199, 255)
    half = size / 2.0
    pad = size * 0.08
    border = size * 0.045
    r_dot = size * 0.055

    raw = bytearray()
    for y in range(size):
        raw.append(0)  # PNG filter type 0 (None)
        dy = y - half
        for x in range(size):
            dx = x - half
            px = bg
            # Outer amber square border
            in_outer = (pad <= x <= size - pad) and (pad <= y <= size - pad)
            in_inner = (pad + border <= x <= size - pad - border) and (pad + border <= y <= size - pad - border)
            if in_outer and not in_inner:
                px = amber
            # Diamond compass needle (|dx|/0.13 + |dy|/0.32 <= 1)
            if (abs(dx) / (size * 0.12) + abs(dy) / (size * 0.32)) <= 1.0:
                px = cream if (dx >= 0 and dy <= 0) else amber
            # Center pivot dot
            if (dx * dx + dy * dy) <= (r_dot * r_dot):
                px = bg
            raw.extend(px)

    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), level=9))
        + png_chunk(b"IEND", b"")
    )


def write_pwa_assets(build_hash: str) -> None:
    """Write zero-dependency PWA manifest, SVG + PNG icons, and auto-versioned Service Worker."""
    icon_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192">
  <rect width="192" height="192" rx="36" fill="#181a1c"/>
  <rect x="14" y="14" width="164" height="164" rx="26" fill="none" stroke="#f59e0b" stroke-width="8"/>
  <polygon points="96,36 116,96 96,156 76,96" fill="#f59e0b"/>
  <polygon points="96,36 116,96 96,96" fill="#fef3c7"/>
  <circle cx="96" cy="96" r="10" fill="#181a1c"/>
</svg>
"""
    manifest_json = """{
  "name": "SurviveOffline Field Handbook",
  "short_name": "SurviveOffline",
  "description": "100% offline civilizational resilience & survival handbook for humans, animals, and local ecosystems.",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "background_color": "#fafaf7",
  "theme_color": "#b45309",
  "icons": [
    {
      "src": "icon-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any maskable"
    },
    {
      "src": "icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any maskable"
    },
    {
      "src": "icon.svg",
      "sizes": "any",
      "type": "image/svg+xml"
    }
  ]
}
"""
    sw_js = f"""const CACHE_NAME = 'survive-offline-{build_hash}';
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon.svg',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', (event) => {{
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
}});

self.addEventListener('fetch', (event) => {{
  event.respondWith(
    caches.match(event.request).then((cached) => {{
      const networkFetch = fetch(event.request)
        .then((response) => {{
          if (response && response.status === 200) {{
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }}
          return response;
        }})
        .catch(() => cached);
      return cached || networkFetch;
    }})
  );
}});
"""
    (DIST_DIR / "icon.svg").write_text(icon_svg, encoding="utf-8")
    (DIST_DIR / "icon-192.png").write_bytes(make_compass_png(192))
    (DIST_DIR / "icon-512.png").write_bytes(make_compass_png(512))
    (DIST_DIR / "manifest.json").write_text(manifest_json, encoding="utf-8")
    (DIST_DIR / "sw.js").write_text(sw_js, encoding="utf-8")
    og_src = ASSETS_DIR / "og-image.png"
    if og_src.exists():
        shutil.copy2(og_src, DIST_DIR / "og-image.png")


if __name__ == "__main__":
    out = build()
    print(f"Built offline handbook: {out} ({out.stat().st_size:,} bytes)")
