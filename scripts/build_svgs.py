#!/usr/bin/env python3
"""
Dual-theme editorial animated SVG generator for @WidyatamaX (Reza Widya Utama / Widyatama).
Generates cohesive Dark and Light SVGs into assets/dark/ and assets/light/.
Pure SVG + GPU-friendly CSS @keyframes and SMIL animations (zero JS, GitHub-safe).
"""

from __future__ import annotations

import base64
import html
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCRIPTS = Path(__file__).resolve().parent

FONT_DISPLAY = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
FONT_SANS = "'Inter', 'Plus Jakarta Sans', 'Segoe UI', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Dual-theme token palettes anchored on Deep Forest Green, Sage Green, Warm Ivory, Muted Gold
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0B1211",
        "bg_alt": "#101B19",
        "forest": "#142B27",
        "sage": "#24483D",
        "sage_soft": "#2F5E50",
        "card": "#101B18",
        "card_inner": "#0D1614",
        "glass": "#142B27",
        "glass_stroke": "#2E564B",
        "ivory": "#F5F4EF",
        "text": "#F5F4EF",
        "text_sub": "#C8D3CE",
        "muted": "#8FA69D",
        "dim": "#4A665D",
        "gold": "#D5A45C",
        "gold_soft": "#E6C285",
        "gold_dim": "#7A5D33",
        "border": "#27433B",
        "border_hi": "#D5A45C",
        "emerald_led": "#5AD4A2",
        "amber_led": "#E3B265",
        "grid_op": "0.18",
        "mesh_op": "0.42",
        "shadow_op": "0.45",
        "plate_bg": "#F5F4EF",
        "plate_ring": "#D5A45C",
    },
    "light": {
        "bg": "#F7F6F2",
        "bg_alt": "#EFECE4",
        "forest": "#142B27",
        "sage": "#24483D",
        "sage_soft": "#2D5B4D",
        "card": "#FFFFFF",
        "card_inner": "#F5F4EF",
        "glass": "#FAF9F5",
        "glass_stroke": "#D8D4C7",
        "ivory": "#F5F4EF",
        "text": "#142B27",
        "text_sub": "#24483D",
        "muted": "#536961",
        "dim": "#98A69F",
        "gold": "#B5833B",
        "gold_soft": "#D5A45C",
        "gold_dim": "#DFC597",
        "border": "#D9D5C9",
        "border_hi": "#B5833B",
        "emerald_led": "#1E8E63",
        "amber_led": "#B5833B",
        "grid_op": "0.35",
        "mesh_op": "0.24",
        "shadow_op": "0.08",
        "plate_bg": "#F5F4EF",
        "plate_ring": "#B5833B",
    },
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def load_undip_data_uri() -> str:
    for candidate in ("undip_emblem.png", "undip_logo.png"):
        p = SCRIPTS / candidate
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"data:image/png;base64,{b64}"
    raise FileNotFoundError("Missing scripts/undip_emblem.png")


def load_telemetry() -> dict:
    """Load GitHub telemetry from live GraphQL (when GITHUB_TOKEN is set) or snapshot JSON."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    user = os.environ.get("GITHUB_USERNAME", "WidyatamaX").strip()
    snapshot_path = SCRIPTS / "telemetry_snapshot.json"
    raw = None

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
              totalCount
              nodes {
                name
                stargazerCount
                forkCount
                languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                  edges {
                    size
                    node { name }
                  }
                }
              }
            }
            contributionsCollection {
              totalCommitContributions
              restrictedContributionsCount
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": user}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "WidyatamaX-Profile-Builder",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                snapshot_path.write_text(json.dumps(raw, indent=2), encoding="utf-8")
        except Exception as exc:
            print(f"Warning: live GraphQL fetch failed ({exc}), falling back to snapshot")

    if raw is None and snapshot_path.exists():
        raw = json.loads(snapshot_path.read_text(encoding="utf-8-sig"))

    # Parse safely with resilient defaults
    total_contribs = 140
    total_commits = 135
    total_prs = 0
    total_issues = 0
    public_repos = 3
    weekly_counts: list[int] = [0] * 26
    lang_totals: dict[str, int] = {"TypeScript": 62, "Rust": 16, "JavaScript": 10, "CSS": 7, "Python": 5}
    best_streak = 0
    active_days = 0

    if raw and "data" in raw and raw["data"].get("user"):
        u = raw["data"]["user"]
        cc = u.get("contributionsCollection", {})
        cal = cc.get("contributionCalendar", {})
        total_contribs = int(cal.get("totalContributions", 0))
        total_commits = int(cc.get("totalCommitContributions", 0)) + int(cc.get("restrictedContributionsCount", 0))
        total_prs = int(cc.get("totalPullRequestContributions", 0))
        total_issues = int(cc.get("totalIssueContributions", 0))

        repos_obj = u.get("repositories", {})
        public_repos = int(repos_obj.get("totalCount", 0))

        # Language aggregation across public non-fork repos (excluding profile SVG generator noise if needed)
        langs: dict[str, int] = {}
        for node in repos_obj.get("nodes", []):
            if not node:
                continue
            for edge in node.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                if lname in {"HTML", "Makefile", "Shell"}:
                    continue
                langs[lname] = langs.get(lname, 0) + int(edge["size"])
        if langs:
            lang_totals = langs

        weeks = cal.get("weeks", [])
        all_days = [d for w in weeks for d in w.get("contributionDays", [])]
        cur = 0
        for d in all_days:
            cnt = int(d.get("contributionCount", 0))
            if cnt > 0:
                active_days += 1
                cur += 1
                if cur > best_streak:
                    best_streak = cur
            else:
                cur = 0

        recent_weeks = weeks[-26:] if len(weeks) >= 26 else weeks
        weekly_counts = [sum(int(d.get("contributionCount", 0)) for d in w.get("contributionDays", [])) for w in recent_weeks]
        while len(weekly_counts) < 26:
            weekly_counts.insert(0, 0)

    # Top 4 languages percentage
    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:4]
    lsum = max(1, sum(v for _, v in sorted_langs))
    top_langs = [(k, round(v * 100.0 / lsum, 1)) for k, v in sorted_langs]

    now_str = datetime.now(timezone.utc).strftime("%b %Y")
    return {
        "total_contribs": total_contribs,
        "total_commits": total_commits,
        "total_prs": total_prs,
        "total_issues": total_issues,
        "public_repos": public_repos,
        "best_streak": max(best_streak, 1),
        "active_days": active_days,
        "weekly_counts": weekly_counts,
        "top_langs": top_langs,
        "updated_label": now_str,
    }


def svg_wrap(width: int, height: int, label: str, defs: str, styles: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">\n'
        f"  <title>{esc(label)}</title>\n"
        f"  <defs>\n{defs}\n  </defs>\n"
        f"  <style>\n"
        f"    text {{ font-family: {FONT_SANS}; }}\n"
        f"    .serif {{ font-family: {FONT_DISPLAY}; }}\n"
        f"    .mono {{ font-family: {FONT_MONO}; }}\n"
        f"    @media (prefers-reduced-motion: reduce) {{\n"
        f"      * {{ animation: none !important; transition: none !important; }}\n"
        f"    }}\n"
        f"{styles}\n"
        f"  </style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def surface_defs(uid: str, t: dict[str, str], is_dark: bool) -> str:
    c1 = "#0B1211" if is_dark else "#F7F6F2"
    c2 = "#11221E" if is_dark else "#F0EDE5"
    c3 = "#0E1917" if is_dark else "#F7F6F2"
    glow1 = "#24483D" if is_dark else "#D5A45C"
    glow2 = "#D5A45C" if is_dark else "#24483D"
    grid_col = "#2B4A41" if is_dark else "#CFC9BA"
    return f"""    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="55%" stop-color="{c2}"/>
      <stop offset="100%" stop-color="{c3}"/>
    </linearGradient>
    <radialGradient id="{uid}-mesh-a" cx="18%" cy="22%" r="58%">
      <stop offset="0%" stop-color="{glow1}" stop-opacity="{t['mesh_op']}"/>
      <stop offset="100%" stop-color="{c1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-mesh-b" cx="86%" cy="78%" r="52%">
      <stop offset="0%" stop-color="{glow2}" stop-opacity="{0.18 if is_dark else 0.14}"/>
      <stop offset="100%" stop-color="{c1}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-gold-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{t['gold']}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="{t['gold_soft']}" stop-opacity="1"/>
      <stop offset="75%" stop-color="{t['gold']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset="48%" stop-color="{t['gold_soft']}" stop-opacity="0.55"/>
      <stop offset="52%" stop-color="{t['ivory']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="{uid}-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{grid_col}" stroke-width="0.7" opacity="{t['grid_op']}"/>
    </pattern>"""


# =====================================================================
# 1. ANIMATED HERO BANNER (1200x410) - UNDIP MEDALLION + ANIMATED GUITAR
# =====================================================================
def build_hero(theme_name: str, undip_uri: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"hero-{theme_name}"

    defs = surface_defs(uid, t, is_dark) + f"""
    <clipPath id="{uid}-clip">
      <rect x="0" y="0" width="1200" height="410" rx="18"/>
    </clipPath>
    <clipPath id="{uid}-medallion-clip">
      <circle cx="835" cy="148" r="54"/>
    </clipPath>
    <linearGradient id="{uid}-card-glass" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{'#18332E' if is_dark else '#FFFFFF'}" stop-opacity="{0.76 if is_dark else 0.92}"/>
      <stop offset="100%" stop-color="{'#0D1816' if is_dark else '#F4F1E8'}" stop-opacity="{0.86 if is_dark else 0.96}"/>
    </linearGradient>
    <linearGradient id="{uid}-neck" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{'#1B3630' if is_dark else '#1A352F'}"/>
      <stop offset="50%" stop-color="{'#24483D' if is_dark else '#24483D'}"/>
      <stop offset="100%" stop-color="{'#142B27' if is_dark else '#142B27'}"/>
    </linearGradient>"""

    styles = f"""    .mesh-drift {{ animation: meshDrift 14s ease-in-out infinite alternate; }}
    .grid-drift {{ animation: gridDrift 22s linear infinite; }}
    .gold-sweep {{ animation: goldSweep 5.5s ease-in-out infinite; }}
    .led-pulse {{ animation: ledPulse 2.4s ease-in-out infinite; }}
    .ring-spin {{ animation: spinSlow 36s linear infinite; transform-origin: 835px 148px; }}
    .ring-spin-rev {{ animation: spinRev 28s linear infinite; transform-origin: 835px 148px; }}
    .harm-wave-1 {{ animation: waveDash 5.2s linear infinite; }}
    .harm-wave-2 {{ animation: waveDash 7.6s linear infinite reverse; }}
    .str-1 {{ animation: vibA 2.2s ease-in-out infinite; transform-origin: 960px 104px; }}
    .str-2 {{ animation: vibB 2.5s ease-in-out infinite 0.18s; transform-origin: 960px 116px; }}
    .str-3 {{ animation: vibA 2.8s ease-in-out infinite 0.36s; transform-origin: 960px 128px; }}
    .str-4 {{ animation: vibB 3.1s ease-in-out infinite 0.54s; transform-origin: 960px 140px; }}
    .str-5 {{ animation: vibA 3.4s ease-in-out infinite 0.72s; transform-origin: 960px 152px; }}
    .str-6 {{ animation: vibB 3.8s ease-in-out infinite 0.90s; transform-origin: 960px 164px; }}
    .ring-rip-1 {{ animation: ripple 3.8s ease-out infinite; transform-origin: 1020px 266px; }}
    .ring-rip-2 {{ animation: ripple 3.8s ease-out infinite 1.9s; transform-origin: 1020px 266px; }}

    @keyframes meshDrift {{
      0% {{ transform: translate(0px, 0px) scale(1); }}
      100% {{ transform: translate(18px, -10px) scale(1.04); }}
    }}
    @keyframes gridDrift {{
      0% {{ transform: translate(0px, 0px); }}
      100% {{ transform: translate(32px, 32px); }}
    }}
    @keyframes goldSweep {{
      0% {{ transform: translateX(-420px); opacity: 0; }}
      18% {{ opacity: 0.9; }}
      82% {{ opacity: 0.9; }}
      100% {{ transform: translateX(1260px); opacity: 0; }}
    }}
    @keyframes ledPulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.38; transform: scale(0.84); }}
    }}
    @keyframes spinSlow {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes spinRev {{
      from {{ transform: rotate(360deg); }}
      to {{ transform: rotate(0deg); }}
    }}
    @keyframes waveDash {{
      from {{ stroke-dashoffset: 0; }}
      to {{ stroke-dashoffset: -120; }}
    }}
    @keyframes vibA {{
      0%, 100% {{ transform: translateY(0px); opacity: 0.85; }}
      25% {{ transform: translateY(-1.8px); opacity: 1; }}
      50% {{ transform: translateY(1.6px); opacity: 0.92; }}
      75% {{ transform: translateY(-1.0px); opacity: 1; }}
    }}
    @keyframes vibB {{
      0%, 100% {{ transform: translateY(0px); opacity: 0.82; }}
      30% {{ transform: translateY(1.9px); opacity: 1; }}
      60% {{ transform: translateY(-1.6px); opacity: 0.92; }}
      85% {{ transform: translateY(0.9px); opacity: 1; }}
    }}
    @keyframes ripple {{
      0% {{ transform: scale(0.75); opacity: 0.65; }}
      100% {{ transform: scale(1.65); opacity: 0; }}
    }}"""

    # Six vibrating editorial guitar strings running across the right composition (from acoustic/electric hybrid soundhole through neck to headstock)
    # Build an editorial minimalist guitar composition on the right (x: 735..1160)
    # Top-left of right panel: UNDIP Official Medallion Housing (cx=835, cy=148)
    # Bottom-right & right edge: Editorial Minimalist Guitar Silhouette + Fretboard + 6 Vibrating Strings + Harmonic Waves
    string_ys = [242, 251, 260, 269, 278, 287]
    string_widths = [0.95, 1.1, 1.25, 1.45, 1.65, 1.9]
    strings_svg = []
    for idx, (sy, sw) in enumerate(zip(string_ys, string_widths), start=1):
        col = t["gold_soft"] if idx <= 3 else t["gold"]
        # Plucked sinusoidal animation via SMIL + CSS vertical shimmer for rich guitar string resonance
        amp = 2.8 if idx % 2 == 1 else -2.6
        mid_x = 928
        d_flat = f"M 762 {sy} Q {mid_x} {sy} 1122 {sy}"
        d_up = f"M 762 {sy} Q {mid_x} {sy - amp:.1f} 1122 {sy}"
        d_dn = f"M 762 {sy} Q {mid_x} {sy + amp:.1f} 1122 {sy}"
        dur = f"{1.8 + idx * 0.28:.2f}s"
        strings_svg.append(
            f'      <path d="{d_flat}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="0.92">\n'
            f'        <animate attributeName="d" values="{d_flat};{d_up};{d_dn};{d_flat}" dur="{dur}" repeatCount="indefinite"/>\n'
            f"      </path>"
        )

    # Fret lines along guitar neck (x: 775..935)
    frets_svg = []
    for fx in (790, 816, 844, 874, 906, 940):
        frets_svg.append(
            f'      <line x1="{fx}" y1="236" x2="{fx}" y2="293" stroke="{t["ivory"]}" stroke-width="1.1" opacity="0.28"/>'
        )
    # Fret inlays (gold dots)
    inlays_svg = (
        f'      <circle cx="830" cy="264.5" r="2.6" fill="{t["gold_soft"]}" opacity="0.72"/>\n'
        f'      <circle cx="890" cy="264.5" r="2.6" fill="{t["gold_soft"]}" opacity="0.72"/>\n'
        f'      <circle cx="923" cy="252" r="2.1" fill="{t["gold_soft"]}" opacity="0.65"/>\n'
        f'      <circle cx="923" cy="277" r="2.1" fill="{t["gold_soft"]}" opacity="0.65"/>'
    )

    # Tuning pegs on minimalist headstock (left end of horizontal neck: x=712..762)
    pegs_svg = []
    for px in (720, 734, 748):
        pegs_svg.append(f'      <circle cx="{px}" cy="233" r="3.4" fill="{t["gold"]}" stroke="{t["forest"]}" stroke-width="1"/>')
        pegs_svg.append(f'      <circle cx="{px}" cy="296" r="3.4" fill="{t["gold"]}" stroke="{t["forest"]}" stroke-width="1"/>')

    # Harmonic wave curves behind strings
    wave_1 = "M 710 338 Q 760 322 810 338 T 910 338 T 1010 338 T 1110 338 T 1170 338"
    wave_2 = "M 710 352 Q 755 366 800 352 T 890 352 T 980 352 T 1070 352 T 1170 352"

    # Focus chips on left bottom
    chips = [
        ("Open-Source Dev", t["emerald_led"]),
        ("Agri-Tech Builder", t["gold"]),
        ("AI Multi-Agent", t["sage_soft"] if not is_dark else "#6EC6A8"),
        ("Motion & 3D", t["gold_soft"]),
    ]
    chip_svgs = []
    cx = 56
    for lbl, dot_col in chips:
        cw = len(lbl) * 7.6 + 34
        chip_svgs.append(
            f'  <g>\n'
            f'    <rect x="{cx}" y="328" width="{cw:.0f}" height="32" rx="16" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="1.2"/>\n'
            f'    <circle cx="{cx + 15}" cy="344" r="3.5" fill="{dot_col}"/>\n'
            f'    <text x="{cx + 26}" y="348.5" fill="{t["text_sub"]}" font-size="12" font-weight="600">{esc(lbl)}</text>\n'
            f"  </g>"
        )
        cx += cw + 10

    body = f"""  <g clip-path="url(#{uid}-clip)">
    <!-- Base editorial surface + drifting grid + atmospheric mesh -->
    <rect width="1200" height="410" fill="url(#{uid}-bg)"/>
    <g class="grid-drift" opacity="0.9">
      <rect x="-32" y="-32" width="1264" height="474" fill="url(#{uid}-grid)"/>
    </g>
    <g class="mesh-drift">
      <rect width="1200" height="410" fill="url(#{uid}-mesh-a)"/>
      <rect width="1200" height="410" fill="url(#{uid}-mesh-b)"/>
    </g>

    <!-- Editorial outer & inner architectural rules -->
    <rect x="1" y="1" width="1198" height="408" rx="17" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
    <line x1="48" y1="58" x2="1152" y2="58" stroke="{t['border']}" stroke-width="1"/>
    <rect x="0" y="57.2" width="380" height="1.8" fill="url(#{uid}-shimmer)" class="gold-sweep"/>

    <!-- Top Editorial Masthead Bar -->
    <circle cx="58" cy="34" r="4.5" fill="{t['emerald_led']}" class="led-pulse" style="transform-origin: 58px 34px;"/>
    <text x="72" y="38" fill="{t['muted']}" font-size="11.5" font-weight="600" letter-spacing="1.4" class="mono">WIDYATAMAX  /  PUBLISHER: WIDYATAMA</text>
    <text x="1150" y="38" text-anchor="end" fill="{t['gold']}" font-size="11.5" font-weight="600" letter-spacing="1.2" class="mono">SEMARANG, INDONESIA  -  DEC 2026</text>

    <!-- LEFT COLUMN: Typography & Identity -->
    <text x="56" y="114" fill="{t['gold']}" font-size="12.5" font-weight="700" letter-spacing="2.2" class="mono">ENGINEERING  ·  AGRI-TECH  ·  CREATIVE MOTION</text>
    <text x="54" y="176" fill="{t['text']}" font-size="52" font-weight="700" letter-spacing="-0.6" class="serif">Reza Widya Utama</text>

    <!-- Shimmering Muted Gold Accent Bar -->
    <rect x="56" y="194" width="220" height="2.4" rx="1.2" fill="url(#{uid}-gold-line)"/>

    <text x="56" y="232" fill="{t['text_sub']}" font-size="17" font-weight="500">Building offline-first software, precision livestock tools, and</text>
    <text x="56" y="256" fill="{t['text_sub']}" font-size="17" font-weight="500">agentic AI workflows from Semarang to open-source communities.</text>

    <text x="56" y="294" fill="{t['muted']}" font-size="13.5" class="mono">S1 Peternakan (Animal Science) - FPP Universitas Diponegoro - Sem. 5</text>

    {"".join(chip_svgs)}

    <!-- RIGHT COMPOSITION: Liquid Glass Frame housing Official UNDIP Emblem + Animated Guitar -->
    <rect x="688" y="76" width="464" height="304" rx="16" fill="url(#{uid}-card-glass)" stroke="{t['glass_stroke']}" stroke-width="1.3"/>
    <!-- Subtle inner top highlight (liquid glass bevel) -->
    <line x1="708" y1="77.2" x2="1132" y2="77.2" stroke="{t['ivory']}" stroke-width="1" opacity="{0.18 if is_dark else 0.75}"/>

    <!-- TOP SECTION OF RIGHT PANEL: Official UNDIP Medallion with Warm Ivory Protective Plate -->
    <g>
      <!-- Outer rotating editorial gold compass ring -->
      <circle cx="835" cy="148" r="65" fill="none" stroke="{t['gold']}" stroke-width="1.1" stroke-dasharray="6 7" opacity="0.65" class="ring-spin"/>
      <circle cx="835" cy="148" r="59.5" fill="none" stroke="{t['sage_soft']}" stroke-width="1" stroke-dasharray="2 5" opacity="0.7" class="ring-spin-rev"/>
      <!-- Warm Ivory protective circular plate: guarantees original UNDIP emblem colors & crisp contrast in BOTH Dark and Light mode -->
      <circle cx="835" cy="148" r="55" fill="{t['plate_bg']}" stroke="{t['plate_ring']}" stroke-width="2.4"/>
      <circle cx="835" cy="148" r="50.5" fill="none" stroke="{t['forest']}" stroke-width="0.9" opacity="0.22"/>
      <image href="{undip_uri}" x="791" y="104" width="88" height="88" preserveAspectRatio="xMidYMid meet" clip-path="url(#{uid}-medallion-clip)"/>
    </g>

    <!-- Academic Crest Caption beside UNDIP Medallion -->
    <text x="916" y="118" fill="{t['gold']}" font-size="11" font-weight="700" letter-spacing="1.8" class="mono">ACADEMIC AFFILIATION</text>
    <text x="916" y="142" fill="{t['text']}" font-size="17" font-weight="700" class="serif">Universitas Diponegoro</text>
    <text x="916" y="163" fill="{t['text_sub']}" font-size="12.5" font-weight="500">Faculty of Animal &amp;</text>
    <text x="916" y="180" fill="{t['text_sub']}" font-size="12.5" font-weight="500">Agricultural Sciences</text>
    <rect x="916" y="191" width="142" height="22" rx="11" fill="{t['forest']}" stroke="{t['gold']}" stroke-width="1"/>
    <text x="987" y="206" text-anchor="middle" fill="{t['ivory']}" font-size="10.5" font-weight="600" letter-spacing="0.8" class="mono">ANIMAL SCIENCE · S5</text>

    <!-- Subtle divider inside right panel -->
    <line x1="712" y1="220" x2="1128" y2="220" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4"/>

    <!-- BOTTOM SECTION OF RIGHT PANEL: Minimalist Editorial Guitar (Headstock + Fretboard + Body Curve + Soundhole + 6 Vibrating Strings) -->
    <g>
      <!-- Acoustic/Modern Guitar Body Contour on right side -->
      <path d="M 960 226 C 992 222 1034 226 1068 232 C 1106 239 1138 250 1138 265 C 1138 280 1106 293 1068 300 C 1034 306 992 310 960 304 C 948 301 944 286 944 265 C 944 244 948 229 960 226 Z"
            fill="{t['forest']}" fill-opacity="{0.78 if is_dark else 0.92}" stroke="{t['gold']}" stroke-width="1.4"/>
      <!-- Soundhole + Expanding Harmonic Pulse Ripples -->
      <circle cx="1020" cy="265" r="24" fill="none" stroke="{t['gold_soft']}" stroke-width="1.1" class="ring-rip-1"/>
      <circle cx="1020" cy="265" r="24" fill="none" stroke="{t['emerald_led']}" stroke-width="1" class="ring-rip-2"/>
      <circle cx="1020" cy="265" r="24" fill="#080F0E" stroke="{t['gold']}" stroke-width="1.6"/>
      <circle cx="1020" cy="265" r="29" fill="none" stroke="{t['gold_soft']}" stroke-width="0.9" stroke-dasharray="3 3" opacity="0.72"/>
      <!-- Bridge on far right -->
      <rect x="1096" y="236" width="12" height="58" rx="3" fill="#0A1312" stroke="{t['gold']}" stroke-width="1.2"/>
      <line x1="1102" y1="240" x2="1102" y2="290" stroke="{t['ivory']}" stroke-width="1.5" opacity="0.85"/>

      <!-- Fretboard Neck -->
      <rect x="762" y="236" width="204" height="57" rx="2" fill="url(#{uid}-neck)" stroke="{t['gold']}" stroke-width="1.1" stroke-opacity="0.75"/>
      <!-- Nut -->
      <rect x="760" y="236" width="4" height="57" fill="{t['ivory']}" opacity="0.9"/>
      {"".join(frets_svg)}
      {inlays_svg}

      <!-- Minimalist Headstock -->
      <path d="M 760 237 L 716 239 C 708 240 706 248 706 264.5 C 706 281 708 289 716 290 L 760 292 Z"
            fill="{t['forest']}" stroke="{t['gold']}" stroke-width="1.3"/>
      {"".join(pegs_svg)}

      <!-- 6 Vibrating Guitar Strings -->
      {"".join(strings_svg)}

      <!-- Flowing Harmonic Audio Waves below guitar -->
      <path d="{wave_1}" fill="none" stroke="{t['gold']}" stroke-width="1.4" stroke-dasharray="14 8" opacity="0.65" class="harm-wave-1"/>
      <path d="{wave_2}" fill="none" stroke="{t['emerald_led']}" stroke-width="1.2" stroke-dasharray="10 10" opacity="0.52" class="harm-wave-2"/>
      <text x="712" y="366" fill="{t['muted']}" font-size="10.5" letter-spacing="1.4" class="mono">HARMONIC SIGNATURE  -  6-STRING RESONANCE</text>
      <text x="1128" y="366" text-anchor="end" fill="{t['gold']}" font-size="10.5" class="mono">E A D G B E</text>
    </g>
  </g>"""

    return svg_wrap(1200, 410, "Reza Widya Utama WidyatamaX Editorial Hero with UNDIP Emblem and Animated Guitar", defs, styles, body)


# =====================================================================
# 2. LIVE TELEMETRY & IDENTITY STRIP (1200x104)
# =====================================================================
def build_telemetry_strip(theme_name: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"strip-{theme_name}"
    defs = surface_defs(uid, t, is_dark)

    styles = """    .led-1 { animation: pulse 2.2s ease-in-out infinite; }
    .led-2 { animation: pulse 2.2s ease-in-out infinite 0.55s; }
    .led-3 { animation: pulse 2.2s ease-in-out infinite 1.10s; }
    .led-4 { animation: pulse 2.2s ease-in-out infinite 1.65s; }
    .sweep { animation: sweep 7s linear infinite; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
    @keyframes sweep { 0% { transform: translateX(-280px); } 100% { transform: translateX(1260px); } }"""

    cards = [
        ("ACADEMIC", "UNDIP Animal Science", "Semester 5 - Agri-Tech Focus", t["gold"], "led-1"),
        ("FLAGSHIP", "OpenFormu Live", "Microsoft Store & Open Source", t["emerald_led"], "led-2"),
        ("ARCHITECTURE", "100% Offline-First", "Tauri v2 - Capacitor 8 - WASM", t["gold_soft"], "led-3"),
        ("SYSTEMS & CRAFT", "AI Agents + 3D Motion", "Multi-Agent Workflows & VFX", t["emerald_led"], "led-4"),
    ]
    cw = 282
    gap = 16
    x0 = 12
    items_svg = []
    for idx, (k, v, sub, led_col, cls) in enumerate(cards):
        x = x0 + idx * (cw + gap)
        items_svg.append(
            f'  <g>\n'
            f'    <rect x="{x}" y="10" width="{cw}" height="84" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.2"/>\n'
            f'    <rect x="{x + 16}" y="10" width="44" height="2.4" rx="1.2" fill="{led_col}" opacity="0.9"/>\n'
            f'    <circle cx="{x + 22}" cy="31" r="4" fill="{led_col}" class="{cls}"/>\n'
            f'    <text x="{x + 34}" y="34.5" fill="{t["muted"]}" font-size="10.5" font-weight="700" letter-spacing="1.4" class="mono">{esc(k)}</text>\n'
            f'    <text x="{x + 18}" y="59" fill="{t["text"]}" font-size="15.5" font-weight="700">{esc(v)}</text>\n'
            f'    <text x="{x + 18}" y="79" fill="{t["muted"]}" font-size="11.5">{esc(sub)}</text>\n'
            f"  </g>"
        )

    body = f"""  <clipPath id="{uid}-c"><rect width="1200" height="104" rx="14"/></clipPath>
  <g clip-path="url(#{uid}-c)">
    <rect width="1200" height="104" fill="none"/>
    {"".join(items_svg)}
    <rect x="0" y="96" width="260" height="1.6" fill="url(#{uid}-shimmer)" opacity="0.7" class="sweep"/>
  </g>"""

    return svg_wrap(1200, 104, "Live Identity and Telemetry Strip for WidyatamaX", defs, styles, body)


# =====================================================================
# 3. SECTION HEADERS (1200x62) - ANIMATED EDITORIAL DIVIDERS
# =====================================================================
def build_section_header(theme_name: str, slug: str, index_label: str, title: str, subtitle: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"sec-{slug}-{theme_name}"
    defs = surface_defs(uid, t, is_dark)

    styles = """    .dot-breath { animation: breath 2.6s ease-in-out infinite; }
    .line-flow { animation: flow 9s linear infinite; }
    @keyframes breath { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
    @keyframes flow { from { stroke-dashoffset: 0; } to { stroke-dashoffset: -72; } }"""

    body = f"""  <rect width="1200" height="62" fill="none"/>
  <rect x="12" y="16" width="52" height="28" rx="14" fill="{t['forest']}" stroke="{t['gold']}" stroke-width="1.2"/>
  <text x="38" y="34" text-anchor="middle" fill="{t['ivory']}" font-size="11.5" font-weight="700" letter-spacing="1" class="mono">{esc(index_label)}</text>
  <text x="80" y="36.5" fill="{t['text']}" font-size="22" font-weight="700" class="serif">{esc(title)}</text>
  <line x1="390" y1="30" x2="860" y2="30" stroke="{t['border']}" stroke-width="1.2" stroke-dasharray="6 6" class="line-flow"/>
  <circle cx="390" cy="30" r="3" fill="{t['gold']}" class="dot-breath"/>
  <circle cx="860" cy="30" r="3" fill="{t['emerald_led']}" class="dot-breath"/>
  <text x="1186" y="34.5" text-anchor="end" fill="{t['muted']}" font-size="11.5" font-weight="600" letter-spacing="1.2" class="mono">{esc(subtitle)}</text>"""

    return svg_wrap(1200, 62, f"Section {index_label}: {title}", defs, styles, body)


# =====================================================================
# 4. FLAGSHIP PROJECT SHOWCASE - OPENFORMU (1200x348)
# =====================================================================
def build_openformu_card(theme_name: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"of-{theme_name}"
    defs = surface_defs(uid, t, is_dark) + f"""
    <clipPath id="{uid}-clip"><rect width="1200" height="348" rx="18"/></clipPath>
    <linearGradient id="{uid}-bar-a" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sage']}"/>
      <stop offset="100%" stop-color="{t['emerald_led']}"/>
    </linearGradient>
    <linearGradient id="{uid}-bar-b" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['gold_dim']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>"""

    styles = """    .sweep { animation: sweep 6.2s ease-in-out infinite; }
    .led { animation: led 2.2s ease-in-out infinite; }
    .bar-1 { animation: bar1 4.2s ease-in-out infinite; transform-origin: 760px 158px; }
    .bar-2 { animation: bar2 4.2s ease-in-out infinite 0.35s; transform-origin: 760px 194px; }
    .bar-3 { animation: bar3 4.2s ease-in-out infinite 0.70s; transform-origin: 760px 230px; }
    .bar-4 { animation: bar4 4.2s ease-in-out infinite 1.05s; transform-origin: 760px 266px; }
    .curve-draw { stroke-dasharray: 420; animation: curveAnim 5.5s ease-in-out infinite; }
    @keyframes sweep { 0% { transform: translateX(-360px); opacity: 0; } 20% { opacity: 0.55; } 80% { opacity: 0.55; } 100% { transform: translateX(1300px); opacity: 0; } }
    @keyframes led { 0%, 100% { opacity: 1; } 50% { opacity: 0.32; } }
    @keyframes bar1 { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.91); } }
    @keyframes bar2 { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.95); } }
    @keyframes bar3 { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.88); } }
    @keyframes bar4 { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.94); } }
    @keyframes curveAnim { 0% { stroke-dashoffset: 420; } 45%, 80% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -420; } }"""

    # Tech stack pills for OpenFormu
    tags = ["Tauri v2", "Capacitor 8", "HiGHS WASM", "350+ Feed DB", "100% Offline"]
    tag_svgs = []
    tx = 46
    for tg in tags:
        tw = len(tg) * 7.6 + 26
        tag_svgs.append(
            f'    <rect x="{tx}" y="232" width="{tw:.0f}" height="28" rx="14" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>\n'
            f'    <text x="{tx + tw/2:.1f}" y="250" text-anchor="middle" fill="{t["text_sub"]}" font-size="11.5" font-weight="600" class="mono">{esc(tg)}</text>'
        )
        tx += tw + 9

    # Animated LP Optimization Matrix on right side (x: 726..1154)
    nutrients = [
        ("Crude Protein (PK)", "21.4%", 286, f"url(#{uid}-bar-a)", "bar-1"),
        ("Metabolizable Energy", "3050 kcal", 322, f"url(#{uid}-bar-b)", "bar-2"),
        ("Calcium / Phosphorus", "1.02 : 0.48", 252, f"url(#{uid}-bar-a)", "bar-3"),
        ("Least-Cost Optimum", "1e-6 LP", 304, f"url(#{uid}-bar-b)", "bar-4"),
    ]
    bars_svg = []
    for idx, (lbl, val, bw, fill_url, bcls) in enumerate(nutrients):
        by = 136 + idx * 36
        bars_svg.append(
            f'    <text x="752" y="{by}" fill="{t["text_sub"]}" font-size="11.5" font-weight="600">{esc(lbl)}</text>\n'
            f'    <text x="1126" y="{by}" text-anchor="end" fill="{t["gold"]}" font-size="11.5" font-weight="700" class="mono">{esc(val)}</text>\n'
            f'    <rect x="752" y="{by + 8}" width="374" height="9" rx="4.5" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="0.8"/>\n'
            f'    <rect x="752" y="{by + 8}" width="{bw}" height="9" rx="4.5" fill="{fill_url}" class="{bcls}"/>'
        )

    body = f"""  <g clip-path="url(#{uid}-clip)">
    <rect width="1200" height="348" fill="url(#{uid}-bg)"/>
    <rect width="1200" height="348" fill="url(#{uid}-grid)"/>
    <rect width="1200" height="348" fill="url(#{uid}-mesh-a)"/>
    <rect x="1" y="1" width="1198" height="346" rx="17" fill="none" stroke="{t['gold']}" stroke-width="1.4" stroke-opacity="0.72"/>

    <!-- Shimmer sweep across top border -->
    <rect x="0" y="0" width="320" height="3" fill="url(#{uid}-shimmer)" class="sweep"/>

    <!-- Left Content Column -->
    <rect x="46" y="34" width="224" height="28" rx="14" fill="{t['forest']}" stroke="{t['emerald_led']}" stroke-width="1.1"/>
    <circle cx="62" cy="48" r="4" fill="{t['emerald_led']}" class="led"/>
    <text x="75" y="52" fill="{t['ivory']}" font-size="11" font-weight="700" letter-spacing="1.2" class="mono">LIVE &amp; PUBLISHED  -  v1.4.2</text>

    <text x="46" y="108" fill="{t['text']}" font-size="40" font-weight="700" class="serif">OpenFormu</text>
    <text x="328" y="104" fill="{t['gold']}" font-size="12" font-weight="700" letter-spacing="1.2" class="mono">PUBLISHER: WIDYATAMA</text>

    <text x="46" y="142" fill="{t['text_sub']}" font-size="15.5" font-weight="500">Cross-platform open-source livestock ration formulation engine,</text>
    <text x="46" y="165" fill="{t['text_sub']}" font-size="15.5" font-weight="500">100% offline-first with HiGHS WebAssembly Linear Programming</text>
    <text x="46" y="188" fill="{t['text_sub']}" font-size="15.5" font-weight="500">and 350+ Indonesian local feed ingredients built in.</text>

    <text x="46" y="216" fill="{t['muted']}" font-size="12" class="mono">Platforms: Windows (Microsoft Store / NSIS) - Linux - Android - Web PWA</text>

    {"".join(tag_svgs)}

    <!-- Visual Action Hints inside clickable card -->
    <rect x="46" y="282" width="214" height="36" rx="8" fill="{t['forest']}" stroke="{t['gold']}" stroke-width="1.2"/>
    <text x="153" y="304.5" text-anchor="middle" fill="{t['ivory']}" font-size="12.5" font-weight="700" class="mono">OPEN GITHUB REPO  -&gt;</text>
    <rect x="272" y="282" width="248" height="36" rx="8" fill="{t['card_inner']}" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="396" y="304.5" text-anchor="middle" fill="{t['gold']}" font-size="12" font-weight="700" class="mono">MICROSOFT STORE &amp; RELEASES</text>

    <!-- Right Column: Live Animated Ration Optimization Telemetry Matrix -->
    <rect x="726" y="30" width="430" height="288" rx="14" fill="{t['card']}" stroke="{t['glass_stroke']}" stroke-width="1.2"/>
    <text x="752" y="60" fill="{t['gold']}" font-size="11" font-weight="700" letter-spacing="1.6" class="mono">SOLVER TELEMETRY  //  HIGHS WASM</text>
    <circle cx="1126" cy="56" r="4" fill="{t['emerald_led']}" class="led"/>
    <line x1="752" y1="74" x2="1130" y2="74" stroke="{t['border']}" stroke-width="1"/>

    <!-- Animated Simplex Convergence Curve -->
    <text x="752" y="92" fill="{t['muted']}" font-size="10.2" class="mono">COST CONVERGENCE CURVE (LOCAL WORKER)</text>
    <path d="M 752 114 C 810 112 850 100 905 97 C 960 94 1020 90 1126 88" fill="none" stroke="{t['border']}" stroke-width="1.4" stroke-dasharray="3 3"/>
    <path d="M 752 114 C 810 112 850 100 905 97 C 960 94 1020 90 1126 88" fill="none" stroke="{t['emerald_led']}" stroke-width="2.2" stroke-linecap="round" class="curve-draw"/>

    {"".join(bars_svg)}

    <line x1="752" y1="286" x2="1130" y2="286" stroke="{t['border']}" stroke-width="1"/>
    <text x="752" y="304" fill="{t['muted']}" font-size="10.5" class="mono">ZERO TELEMETRY  -  ZERO CLOUD  -  MIT LICENSE</text>
  </g>"""

    return svg_wrap(1200, 348, "OpenFormu Flagship Open-Source Livestock Feed Formulation Engine", defs, styles, body)


# =====================================================================
# 5. ACTION BUTTON SVGS (Dual-Theme Cohesive Pills - Zero Generic Shields)
# =====================================================================
def build_action_button(theme_name: str, slug: str, width: int, label: str, sub: str, accent_key: str) -> str:
    t = THEMES[theme_name]
    uid = f"btn-{slug}-{theme_name}"
    accent = t[accent_key]
    styles = """    .dot { animation: dp 2.4s ease-in-out infinite; }
    .sh { animation: sh 5s ease-in-out infinite; }
    @keyframes dp { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
    @keyframes sh { 0% { transform: translateX(-120px); opacity: 0; } 25% { opacity: 0.6; } 75% { opacity: 0.6; } 100% { transform: translateX(360px); opacity: 0; } }"""

    defs = f"""    <clipPath id="{uid}-c"><rect x="1" y="1" width="{width - 2}" height="50" rx="10"/></clipPath>
    <linearGradient id="{uid}-s" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>"""

    body = f"""  <g clip-path="url(#{uid}-c)">
    <rect x="1" y="1" width="{width - 2}" height="50" rx="10" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.3"/>
    <rect x="1" y="48.5" width="{width - 2}" height="2.5" fill="{accent}" opacity="0.88"/>
    <rect x="0" y="0" width="90" height="52" fill="url(#{uid}-s)" opacity="0.22" class="sh"/>
    <circle cx="22" cy="26" r="4" fill="{accent}" class="dot"/>
    <text x="36" y="23" fill="{t['text']}" font-size="13" font-weight="700">{esc(label)}</text>
    <text x="36" y="38.5" fill="{t['muted']}" font-size="10.2" class="mono">{esc(sub)}</text>
    <text x="{width - 16}" y="25" text-anchor="end" fill="{accent}" font-size="13" font-weight="700" class="mono">-&gt;</text>
  </g>"""

    return svg_wrap(width, 52, f"{label} - {sub}", defs, styles, body)


# =====================================================================
# 6. R&D VAULT / CLASSIFIED LEAKS (1200x340) - MYSTERIOUS REDACTED SIGNALS
# =====================================================================
def build_vault_leaks(theme_name: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"vault-{theme_name}"
    defs = surface_defs(uid, t, is_dark) + f"""
    <clipPath id="{uid}-clip"><rect width="1200" height="340" rx="18"/></clipPath>
    <linearGradient id="{uid}-scanline" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gold']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>"""

    styles = """    .scan { animation: scanY 4.6s linear infinite; }
    .blink-r { animation: blinkR 1.9s steps(2, start) infinite; }
    .radar-rot { animation: radarSpin 6.5s linear infinite; transform-origin: 1054px 168px; }
    .node-pulse-1 { animation: np 2.2s ease-in-out infinite; }
    .node-pulse-2 { animation: np 2.2s ease-in-out infinite 0.7s; }
    .node-pulse-3 { animation: np 2.2s ease-in-out infinite 1.4s; }
    .prog-slide { animation: pslide 3.4s ease-in-out infinite; }
    @keyframes scanY { 0% { transform: translateY(-40px); } 100% { transform: translateY(340px); } }
    @keyframes blinkR { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0.35; } }
    @keyframes radarSpin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes np { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }
    @keyframes pslide { 0% { transform: translateX(-80px); } 100% { transform: translateX(340px); } }"""

    # Animated DSP audio bars for SIGNAL_01 (Rust audio DSP + vibrating guitar string)
    bar_heights = [12, 26, 38, 20, 44, 30, 16, 40, 28, 18, 36, 46, 24, 14, 32, 22]
    dsp_bars = []
    for idx, bh in enumerate(bar_heights):
        bx = 56 + idx * 14
        min_h = max(6, bh // 3)
        dur = f"{1.1 + (idx % 5) * 0.22:.2f}s"
        col = t["gold"] if idx % 3 == 0 else t["emerald_led"]
        dsp_bars.append(
            f'      <rect x="{bx}" y="{198 - bh/2:.1f}" width="7" height="{bh}" rx="3.5" fill="{col}" opacity="0.88">\n'
            f'        <animate attributeName="height" values="{min_h};{bh};{min_h}" dur="{dur}" repeatCount="indefinite"/>\n'
            f'        <animate attributeName="y" values="{198 - min_h/2:.1f};{198 - bh/2:.1f};{198 - min_h/2:.1f}" dur="{dur}" repeatCount="indefinite"/>\n'
            f"      </rect>"
        )

    # Vibrating string across SIGNAL_01 DSP scope
    dsp_string = (
        f'      <path d="M 52 198 Q 168 198 286 198" fill="none" stroke="{t["ivory"] if is_dark else t["forest"]}" stroke-width="1.3" opacity="0.7">\n'
        f'        <animate attributeName="d" values="M 52 198 Q 168 188 286 198;M 52 198 Q 168 208 286 198;M 52 198 Q 168 188 286 198" dur="1.7s" repeatCount="indefinite"/>\n'
        f"      </path>"
    )

    body = f"""  <g clip-path="url(#{uid}-clip)">
    <rect width="1200" height="340" fill="url(#{uid}-bg)"/>
    <rect width="1200" height="340" fill="url(#{uid}-grid)"/>
    <rect width="1200" height="340" fill="url(#{uid}-mesh-b)"/>
    <rect x="1" y="1" width="1198" height="338" rx="17" fill="none" stroke="{t['border']}" stroke-width="1.4"/>

    <!-- Subtle full-height telemetry radar scanline -->
    <rect x="0" y="0" width="1200" height="28" fill="url(#{uid}-scanline)" class="scan"/>

    <!-- LEFT CARD: SIGNAL_01 // REDACTED (Rust Real-Time Audio DSP for Musicians) -->
    <rect x="28" y="26" width="558" height="288" rx="14" fill="{t['card']}" stroke="{t['gold']}" stroke-width="1.2" stroke-opacity="0.7"/>
    <rect x="50" y="46" width="218" height="24" rx="12" fill="{t['forest']}" stroke="{t['gold']}" stroke-width="1"/>
    <circle cx="64" cy="58" r="3.5" fill="{t['gold']}" class="blink-r"/>
    <text x="76" y="61.5" fill="{t['ivory']}" font-size="10.5" font-weight="700" letter-spacing="1.2" class="mono">[SIGNAL_01 // REDACTED]</text>
    <text x="562" y="61.5" text-anchor="end" fill="{t['muted']}" font-size="10.5" class="mono">ENC: AES-LAB</text>

    <text x="50" y="102" fill="{t['text']}" font-size="22" font-weight="700" class="serif">Project</text>
    <rect x="134" y="83" width="138" height="24" rx="4" fill="{t['text']}" opacity="0.88" class="blink-r"/>
    <text x="203" y="99" text-anchor="middle" fill="{t['bg']}" font-size="11" font-weight="700" letter-spacing="1.4" class="mono">[REDACTED]</text>

    <text x="50" y="128" fill="{t['text_sub']}" font-size="13.5">Low-level Rust audio DSP engine and 100% offline practice</text>
    <text x="50" y="147" fill="{t['text_sub']}" font-size="13.5">toolkit for musicians - cross-platform Windows &amp; Android.</text>

    <!-- Live Audio Waveform + Vibrating String Scope -->
    <rect x="48" y="166" width="248" height="64" rx="8" fill="{t['card_inner']}" stroke="{t['border']}" stroke-width="1"/>
    {"".join(dsp_bars)}
    {dsp_string}

    <!-- Signal Spec Side Note -->
    <text x="314" y="185" fill="{t['gold']}" font-size="10.5" font-weight="700" class="mono">CORE ENGINE</text>
    <text x="314" y="203" fill="{t['text']}" font-size="12.5" font-weight="600">Rust Real-Time DSP</text>
    <text x="314" y="221" fill="{t['muted']}" font-size="11" class="mono">Zero-Latency - Offline</text>

    <!-- Encrypted Progress Bar -->
    <text x="50" y="256" fill="{t['muted']}" font-size="10.5" letter-spacing="1.2" class="mono">BUILD TELEMETRY  -  ENCRYPTED STREAM</text>
    <text x="562" y="256" text-anchor="end" fill="{t['gold']}" font-size="10.5" class="mono">[LOCKED]</text>
    <clipPath id="{uid}-p1"><rect x="50" y="266" width="512" height="10" rx="5"/></clipPath>
    <rect x="50" y="266" width="512" height="10" rx="5" fill="{t['card_inner']}" stroke="{t['border']}" stroke-width="1"/>
    <g clip-path="url(#{uid}-p1)">
      <rect x="50" y="266" width="330" height="10" fill="{t['sage']}"/>
      <rect x="50" y="266" width="90" height="10" fill="{t['gold']}" opacity="0.85" class="prog-slide"/>
    </g>
    <text x="50" y="298" fill="{t['muted']}" font-size="10.5" class="mono">STATUS: INTERNAL R&amp;D  -  RELEASE WINDOW UNANNOUNCED</text>

    <!-- RIGHT CARD: SIGNAL_02 // IN THE LAB (Offline Utilities + Multi-Agent AI + Strategic Tools) -->
    <rect x="614" y="26" width="558" height="288" rx="14" fill="{t['card']}" stroke="{t['glass_stroke']}" stroke-width="1.2"/>
    <rect x="636" y="46" width="230" height="24" rx="12" fill="{t['forest']}" stroke="{t['emerald_led']}" stroke-width="1"/>
    <circle cx="650" cy="58" r="3.5" fill="{t['emerald_led']}" class="node-pulse-1"/>
    <text x="662" y="61.5" fill="{t['ivory']}" font-size="10.5" font-weight="700" letter-spacing="1.2" class="mono">[SIGNAL_02 // IN THE LAB]</text>
    <text x="1148" y="61.5" text-anchor="end" fill="{t['emerald_led']}" font-size="10.5" class="mono">ACTIVE NODE</text>

    <text x="636" y="102" fill="{t['text']}" font-size="22" font-weight="700" class="serif">Lab Experiments</text>
    <rect x="852" y="83" width="246" height="24" rx="4" fill="{t['card_inner']}" stroke="{t['gold']}" stroke-width="1"/>
    <text x="975" y="99" text-anchor="middle" fill="{t['gold']}" font-size="10" font-weight="700" letter-spacing="1.0" class="mono">[CLASSIFIED / WORK IN PROGRESS]</text>

    <text x="636" y="130" fill="{t['text_sub']}" font-size="13.5">Local offline-first utilities, multi-agent AI orchestration,</text>
    <text x="636" y="149" fill="{t['text_sub']}" font-size="13.5">and interactive strategic tools under active prototyping.</text>

    <!-- Signal Node List (left of radar) -->
    <g>
      <circle cx="646" cy="184" r="4" fill="{t['emerald_led']}" class="node-pulse-1"/>
      <text x="660" y="188" fill="{t['text']}" font-size="12.5" font-weight="600">Local-First Utility Architecture</text>

      <circle cx="646" cy="214" r="4" fill="{t['gold']}" class="node-pulse-2"/>
      <text x="660" y="218" fill="{t['text']}" font-size="12.5" font-weight="600">Multi-Agent AI Orchestration</text>

      <circle cx="646" cy="244" r="4" fill="{t['sage_soft'] if not is_dark else '#6EC6A8'}" class="node-pulse-3"/>
      <text x="660" y="248" fill="{t['text']}" font-size="12.5" font-weight="600">Interactive Strategic Tooling</text>
    </g>

    <!-- Live Rotating Radar Scope on Far Right -->
    <g>
      <circle cx="1054" cy="198" r="64" fill="{t['card_inner']}" stroke="{t['border']}" stroke-width="1.2"/>
      <circle cx="1054" cy="198" r="44" fill="none" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4"/>
      <circle cx="1054" cy="198" r="22" fill="none" stroke="{t['border']}" stroke-width="1"/>
      <line x1="990" y1="198" x2="1118" y2="198" stroke="{t['border']}" stroke-width="0.9"/>
      <line x1="1054" y1="134" x2="1054" y2="262" stroke="{t['border']}" stroke-width="0.9"/>
      <g class="radar-rot" style="transform-origin: 1054px 198px;">
        <path d="M 1054 198 L 1054 134 A 64 64 0 0 1 1106 160 Z" fill="{t['emerald_led']}" opacity="0.22"/>
        <line x1="1054" y1="198" x2="1054" y2="134" stroke="{t['emerald_led']}" stroke-width="1.8"/>
      </g>
      <circle cx="1082" cy="176" r="3.5" fill="{t['gold']}" class="node-pulse-1"/>
      <circle cx="1028" cy="218" r="3.2" fill="{t['emerald_led']}" class="node-pulse-2"/>
      <circle cx="1076" cy="226" r="2.8" fill="{t['gold_soft']}" class="node-pulse-3"/>
      <circle cx="1054" cy="198" r="3.5" fill="{t['text']}"/>
    </g>

    <line x1="636" y1="276" x2="1148" y2="276" stroke="{t['border']}" stroke-width="1"/>
    <text x="636" y="298" fill="{t['muted']}" font-size="10.5" class="mono">SIGNAL: ACTIVE  -  DETAILS SEALED UNTIL PUBLIC RELEASE</text>
  </g>"""

    return svg_wrap(1200, 340, "Classified Research and Development Leaks Vault", defs, styles, body)


# =====================================================================
# 7. UNIFIED ANIMATED TECH STACK & CREATIVE DOCK (1200x366)
# =====================================================================
def build_stack_dock(theme_name: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"dock-{theme_name}"
    defs = surface_defs(uid, t, is_dark)

    styles = """    .fl-1 { animation: floatS 4.4s ease-in-out infinite; }
    .fl-2 { animation: floatS 4.4s ease-in-out infinite 0.55s; }
    .fl-3 { animation: floatS 4.4s ease-in-out infinite 1.10s; }
    .fl-4 { animation: floatS 4.4s ease-in-out infinite 1.65s; }
    .fl-5 { animation: floatS 4.4s ease-in-out infinite 2.20s; }
    .fl-6 { animation: floatS 4.4s ease-in-out infinite 2.75s; }
    .dot-b { animation: db 2.6s ease-in-out infinite; }
    @keyframes floatS { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-3.5px); } }
    @keyframes db { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }"""

    # 3 Editorial Columns: Engineering Core | AI & Multi-Agent | Creative Motion & 3D
    columns = [
        (
            "ENGINEERING CORE",
            "Cross-Platform & Systems",
            t["emerald_led"],
            [
                ("Rust", "Native Core & DSP"),
                ("TypeScript", "Strict App Logic"),
                ("Tauri v2", "Desktop Runtime"),
                ("Capacitor 8", "Android Bridge"),
                ("WebAssembly", "HiGHS LP Solver"),
                ("Python", "Tooling & Data"),
            ],
        ),
        (
            "AI & MULTI-AGENT",
            "Workflows & Automation",
            t["gold"],
            [
                ("Google Gemini", "Multimodal Reasoning"),
                ("Antigravity", "Agentic Engineering"),
                ("OpenCode", "Terminal Coding CLI"),
                ("Hermes", "Autonomous Tasks"),
                ("MCP Servers", "Tool Orchestration"),
                ("Offline-First", "IndexedDB & PWA"),
            ],
        ),
        (
            "CREATIVE & 3D",
            "Motion Design & Visuals",
            t["sage_soft"] if not is_dark else "#7BD8B3",
            [
                ("After Effects", "Motion Graphics"),
                ("Premiere Pro", "Editorial Cut & Grade"),
                ("Blender", "3D Modeling & Render"),
                ("Motion SVG", "Vector Choreography"),
                ("React & Vite", "Interactive UI"),
                ("Tailwind CSS", "Design Systems"),
            ],
        ),
    ]

    col_w = 368
    gap = 20
    x0 = 28
    cols_svg = []
    for c_idx, (title, sub, acc, items) in enumerate(columns):
        cx = x0 + c_idx * (col_w + gap)
        pills_svg = []
        for i_idx, (name, role) in enumerate(items):
            row = i_idx // 2
            col = i_idx % 2
            px = cx + 18 + col * 170
            py = 104 + row * 74
            fcls = f"fl-{(i_idx + c_idx) % 6 + 1}"
            pills_svg.append(
                f'    <g class="{fcls}">\n'
                f'      <rect x="{px}" y="{py}" width="160" height="60" rx="10" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="1.1"/>\n'
                f'      <rect x="{px + 12}" y="{py + 12}" width="3.2" height="36" rx="1.6" fill="{acc}" opacity="0.88"/>\n'
                f'      <text x="{px + 24}" y="{py + 29}" fill="{t["text"]}" font-size="13" font-weight="700">{esc(name)}</text>\n'
                f'      <text x="{px + 24}" y="{py + 46}" fill="{t["muted"]}" font-size="10.2" class="mono">{esc(role)}</text>\n'
                f"    </g>"
            )

        cols_svg.append(
            f'  <g>\n'
            f'    <rect x="{cx}" y="24" width="{col_w}" height="318" rx="14" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.2"/>\n'
            f'    <rect x="{cx + 20}" y="24" width="64" height="2.6" rx="1.3" fill="{acc}"/>\n'
            f'    <circle cx="{cx + 24}" cy="52" r="4" fill="{acc}" class="dot-b"/>\n'
            f'    <text x="{cx + 36}" y="56" fill="{t["text"]}" font-size="12.5" font-weight="700" letter-spacing="1.4" class="mono">{esc(title)}</text>\n'
            f'    <text x="{cx + 20}" y="76" fill="{t["muted"]}" font-size="11.5">{esc(sub)}</text>\n'
            f'    <line x1="{cx + 18}" y1="88" x2="{cx + col_w - 18}" y2="88" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'{"".join(pills_svg)}\n'
            f"  </g>"
        )

    body = f"""  <clipPath id="{uid}-c"><rect width="1200" height="366" rx="18"/></clipPath>
  <g clip-path="url(#{uid}-c)">
    <rect width="1200" height="366" fill="url(#{uid}-bg)"/>
    <rect width="1200" height="366" fill="url(#{uid}-grid)"/>
    <rect width="1200" height="366" fill="url(#{uid}-mesh-a)"/>
    <rect x="1" y="1" width="1198" height="364" rx="17" fill="none" stroke="{t['border']}" stroke-width="1.4"/>
    {"".join(cols_svg)}
  </g>"""

    return svg_wrap(1200, 366, "Unified Animated Tech Stack, AI Agents, and Creative Motion Dock", defs, styles, body)


# =====================================================================
# 8. DYNAMIC GITHUB TELEMETRY CARD (1200x294) - AUTO-UPDATED BY ACTIONS
# =====================================================================
def build_github_telemetry(theme_name: str, stats: dict) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"tel-{theme_name}"
    defs = surface_defs(uid, t, is_dark) + f"""
    <linearGradient id="{uid}-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['emerald_led']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['emerald_led']}" stop-opacity="0.02"/>
    </linearGradient>"""

    styles = """    .led { animation: led 2.4s ease-in-out infinite; }
    .wave-draw { stroke-dasharray: 800; animation: wdraw 4.8s ease-in-out infinite alternate; }
    .bar-grow { animation: bgrow 3.6s ease-in-out infinite alternate; }
    @keyframes led { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
    @keyframes wdraw { 0% { stroke-dashoffset: 180; } 100% { stroke-dashoffset: 0; } }
    @keyframes bgrow { 0% { opacity: 0.82; } 100% { opacity: 1; } }"""

    # Build smooth 26-week contribution activity wave (x: 420..820, y: 120..226)
    wk = stats["weekly_counts"]
    max_w = max(1, max(wk))
    x_start, x_end = 426.0, 822.0
    y_base, y_top = 224.0, 126.0
    step = (x_end - x_start) / max(1, len(wk) - 1)
    pts = []
    for i, val in enumerate(wk):
        px = x_start + i * step
        py = y_base - (val / max_w) * (y_base - y_top)
        pts.append((px, py))

    # Smooth quadratic spline through points
    d_line = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d_line += f" Q {x0:.1f} {y0:.1f} {mx:.1f} {my:.1f}"
    d_line += f" L {pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    d_area = f"{d_line} L {x_end:.1f} {y_base:.1f} L {x_start:.1f} {y_base:.1f} Z"

    # Peak marker
    peak_idx = max(range(len(wk)), key=lambda i: wk[i])
    peak_x, peak_y = pts[peak_idx]

    # Language bars (right panel x: 866..1150)
    lang_colors = [t["emerald_led"], t["gold"], t["sage_soft"] if not is_dark else "#6EC6A8", t["gold_soft"]]
    lang_svgs = []
    for idx, (lname, pct) in enumerate(stats["top_langs"]):
        ly = 114 + idx * 40
        bar_w = max(12.0, 260.0 * (pct / 100.0))
        lcol = lang_colors[idx % len(lang_colors)]
        lang_svgs.append(
            f'    <text x="876" y="{ly}" fill="{t["text_sub"]}" font-size="12" font-weight="600">{esc(lname)}</text>\n'
            f'    <text x="1136" y="{ly}" text-anchor="end" fill="{t["gold"]}" font-size="11.5" font-weight="700" class="mono">{pct:.1f}%</text>\n'
            f'    <rect x="876" y="{ly + 8}" width="260" height="8" rx="4" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="0.8"/>\n'
            f'    <rect x="876" y="{ly + 8}" width="{bar_w:.1f}" height="8" rx="4" fill="{lcol}" class="bar-grow"/>'
        )

    # Metric tiles on left panel
    metrics = [
        ("CONTRIBUTIONS (1Y)", str(stats["total_contribs"]), t["emerald_led"]),
        ("COMMITS LOGGED", str(stats["total_commits"]), t["gold"]),
        ("BEST STREAK", f"{stats['best_streak']}d", t["gold_soft"]),
        ("ACTIVE DAYS", str(stats["active_days"]), t["emerald_led"]),
    ]
    metric_svgs = []
    for idx, (mlbl, mval, mcol) in enumerate(metrics):
        row = idx // 2
        col = idx % 2
        mx = 46 + col * 168
        my = 96 + row * 86
        metric_svgs.append(
            f'    <rect x="{mx}" y="{my}" width="156" height="74" rx="10" fill="{t["card_inner"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'    <circle cx="{mx + 16}" cy="{my + 20}" r="3" fill="{mcol}" class="led"/>\n'
            f'    <text x="{mx + 26}" y="{my + 23.5}" fill="{t["muted"]}" font-size="9.5" font-weight="700" letter-spacing="0.8" class="mono">{esc(mlbl)}</text>\n'
            f'    <text x="{mx + 16}" y="{my + 57}" fill="{t["text"]}" font-size="26" font-weight="700" class="serif">{esc(mval)}</text>'
        )

    body = f"""  <clipPath id="{uid}-c"><rect width="1200" height="294" rx="18"/></clipPath>
  <g clip-path="url(#{uid}-c)">
    <rect width="1200" height="294" fill="url(#{uid}-bg)"/>
    <rect width="1200" height="294" fill="url(#{uid}-grid)"/>
    <rect width="1200" height="294" fill="url(#{uid}-mesh-a)"/>
    <rect x="1" y="1" width="1198" height="292" rx="17" fill="none" stroke="{t['border']}" stroke-width="1.4"/>

    <!-- Left Panel: Core Counts -->
    <rect x="28" y="24" width="356" height="246" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
    <circle cx="48" cy="50" r="4" fill="{t['emerald_led']}" class="led"/>
    <text x="60" y="54" fill="{t['gold']}" font-size="11" font-weight="700" letter-spacing="1.4" class="mono">GITHUB TELEMETRY</text>
    <text x="364" y="54" text-anchor="end" fill="{t['muted']}" font-size="10.5" class="mono">AUTO-SYNC</text>
    <line x1="46" y1="68" x2="366" y2="68" stroke="{t['border']}" stroke-width="1"/>
    {"".join(metric_svgs)}

    <!-- Center Panel: 26-Week Contribution Activity Wave -->
    <rect x="404" y="24" width="436" height="246" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="426" y="54" fill="{t['text']}" font-size="14" font-weight="700">26-Week Contribution Wave</text>
    <text x="818" y="54" text-anchor="end" fill="{t['gold']}" font-size="10.5" class="mono">PEAK: {max_w}/WK</text>
    <line x1="426" y1="68" x2="818" y2="68" stroke="{t['border']}" stroke-width="1"/>

    <!-- Subtle horizontal chart gridlines -->
    <line x1="426" y1="126" x2="822" y2="126" stroke="{t['border']}" stroke-width="0.8" stroke-dasharray="3 4"/>
    <line x1="426" y1="175" x2="822" y2="175" stroke="{t['border']}" stroke-width="0.8" stroke-dasharray="3 4"/>
    <line x1="426" y1="224" x2="822" y2="224" stroke="{t['border']}" stroke-width="1"/>

    <path d="{d_area}" fill="url(#{uid}-area)"/>
    <path d="{d_line}" fill="none" stroke="{t['emerald_led']}" stroke-width="2.4" stroke-linecap="round" class="wave-draw"/>
    <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.5" fill="{t['gold']}" stroke="{t['card']}" stroke-width="1.8" class="led"/>
    <text x="426" y="250" fill="{t['muted']}" font-size="10.5" class="mono">UPDATED VIA GITHUB ACTIONS  -  {esc(stats['updated_label'])}</text>

    <!-- Right Panel: Public Language Composition -->
    <rect x="860" y="24" width="312" height="246" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
    <text x="876" y="54" fill="{t['text']}" font-size="14" font-weight="700">Language Footprint</text>
    <text x="1150" y="54" text-anchor="end" fill="{t['muted']}" font-size="10.5" class="mono">PUBLIC REPOS</text>
    <line x1="876" y1="68" x2="1150" y2="68" stroke="{t['border']}" stroke-width="1"/>
    {"".join(lang_svgs)}
  </g>"""

    return svg_wrap(1200, 294, "Dynamic GitHub Telemetry and Contribution Wave for WidyatamaX", defs, styles, body)


# =====================================================================
# 9. ANIMATED HARMONIC WAVE FOOTER (1200x168)
# =====================================================================
def build_footer(theme_name: str) -> str:
    t = THEMES[theme_name]
    is_dark = theme_name == "dark"
    uid = f"ft-{theme_name}"
    defs = surface_defs(uid, t, is_dark)

    styles = """    .hw-1 { animation: hw1 6.5s linear infinite; }
    .hw-2 { animation: hw2 8.5s linear infinite; }
    .hw-3 { animation: hw1 10.5s linear infinite; }
    .led { animation: led 2.6s ease-in-out infinite; }
    @keyframes hw1 { from { transform: translateX(0px); } to { transform: translateX(-240px); } }
    @keyframes hw2 { from { transform: translateX(-240px); } to { transform: translateX(0px); } }
    @keyframes led { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }"""

    # Seamless periodic guitar harmonic waves (period = 240px, drawn across 0..1680)
    def sine_path(y0: float, amp: float, phase: float = 0.0) -> str:
        pts = []
        for x in range(0, 1681, 15):
            y = y0 + math.sin((x / 240.0) * 2 * math.pi + phase) * amp
            pts.append(f"{'M' if x == 0 else 'L'} {x} {y:.1f}")
        return " ".join(pts)

    p1 = sine_path(118, 9.0, 0.0)
    p2 = sine_path(124, 6.5, 1.4)
    p3 = sine_path(130, 4.5, 2.8)

    body = f"""  <clipPath id="{uid}-c"><rect width="1200" height="168" rx="18"/></clipPath>
  <g clip-path="url(#{uid}-c)">
    <rect width="1200" height="168" fill="url(#{uid}-bg)"/>
    <rect width="1200" height="168" fill="url(#{uid}-mesh-b)"/>
    <rect x="1" y="1" width="1198" height="166" rx="17" fill="none" stroke="{t['border']}" stroke-width="1.4"/>

    <!-- Top gold hairline -->
    <rect x="180" y="1" width="840" height="2" fill="url(#{uid}-gold-line)"/>

    <!-- Flowing Harmonic Guitar Waves -->
    <path d="{p1}" fill="none" stroke="{t['gold']}" stroke-width="1.6" opacity="0.62" class="hw-1"/>
    <path d="{p2}" fill="none" stroke="{t['emerald_led']}" stroke-width="1.3" opacity="0.48" class="hw-2"/>
    <path d="{p3}" fill="none" stroke="{t['sage_soft']}" stroke-width="1.1" opacity="0.52" class="hw-3"/>

    <!-- Footer Editorial Signoff -->
    <circle cx="48" cy="48" r="4" fill="{t['emerald_led']}" class="led"/>
    <text x="62" y="52" fill="{t['gold']}" font-size="11.5" font-weight="700" letter-spacing="1.6" class="mono">SIGNAL CLEAR  -  OPEN TO COLLABORATION</text>
    <text x="1152" y="52" text-anchor="end" fill="{t['muted']}" font-size="11.5" class="mono">SEMARANG, INDONESIA</text>

    <text x="600" y="88" text-anchor="middle" fill="{t['text']}" font-size="20" font-weight="700" class="serif">Reza Widya Utama  -  WidyatamaX</text>
    <text x="600" y="150" text-anchor="middle" fill="{t['muted']}" font-size="11.5" class="mono">Crafted with precision, offline-first principles, and six strings in tune.</text>
  </g>"""

    return svg_wrap(1200, 168, "Animated Harmonic Wave Footer for WidyatamaX", defs, styles, body)


def write_svg(rel_path: str, content: str) -> None:
    # Strict XML validation before writing
    ET.fromstring(content.encode("utf-8"))
    # Enforce zero em dash / en dash inside generated SVG copy
    if "\u2014" in content or "\u2013" in content:
        raise ValueError(f"Forbidden em/en dash found in {rel_path}")
    out = ASSETS / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main() -> None:
    undip_uri = load_undip_data_uri()
    stats = load_telemetry()

    sections = [
        ("about", "01", "Identity & Craft", "ANIMAL SCIENCE MEETS SOFTWARE"),
        ("flagship", "02", "Flagship Release", "OPEN-SOURCE & MICROSOFT STORE"),
        ("vault", "03", "R&D Vault", "CLASSIFIED SIGNALS & LABS"),
        ("stack", "04", "Tech & Creative Dock", "SYSTEMS - AI AGENTS - MOTION"),
        ("telemetry", "05", "Live Telemetry", "AUTO-SYNCED VIA GITHUB ACTIONS"),
    ]

    action_buttons = [
        ("github-repo", 278, "OpenFormu on GitHub", "WidyatamaX/OpenFormu (v1.4.2)", "emerald_led"),
        ("ms-store", 282, "Microsoft Store", "Publisher: Widyatama (Windows)", "gold"),
        ("web-pwa", 268, "Launch Web PWA", "widyatamax.github.io/OpenFormu", "sage_soft"),
        ("contact-gh", 224, "GitHub Profile", "github.com/WidyatamaX", "emerald_led"),
        ("contact-mail", 296, "Direct Email", "rezawidyautama567@gmail.com", "gold"),
    ]

    count = 0
    for theme in ("dark", "light"):
        write_svg(f"{theme}/hero.svg", build_hero(theme, undip_uri))
        count += 1
        write_svg(f"{theme}/telemetry-strip.svg", build_telemetry_strip(theme))
        count += 1
        write_svg(f"{theme}/openformu.svg", build_openformu_card(theme))
        count += 1
        write_svg(f"{theme}/vault-leaks.svg", build_vault_leaks(theme))
        count += 1
        write_svg(f"{theme}/stack-dock.svg", build_stack_dock(theme))
        count += 1
        write_svg(f"{theme}/github-telemetry.svg", build_github_telemetry(theme, stats))
        count += 1
        write_svg(f"{theme}/footer.svg", build_footer(theme))
        count += 1

        for slug, idx_lbl, title, sub in sections:
            write_svg(f"{theme}/section-{slug}.svg", build_section_header(theme, slug, idx_lbl, title, sub))
            count += 1

        for bslug, bw, blbl, bsub, bacc in action_buttons:
            write_svg(f"{theme}/btn-{bslug}.svg", build_action_button(theme, bslug, bw, blbl, bsub, bacc))
            count += 1

    print(f"Generated and validated {count} dual-theme animated SVGs in {ASSETS}/dark and {ASSETS}/light")


if __name__ == "__main__":
    main()
