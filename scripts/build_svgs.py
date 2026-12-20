#!/usr/bin/env python3
"""
Full-Motion Dark Nightscape & RPG-Box SVG generator for @WidyatamaX (Reza Widya Utama).
Responsive desktop (1200px) and mobile (480px) GitHub-safe animated SVGs.
Pure SVG + GPU-friendly CSS @keyframes and SMIL animations (zero JS, zero external fonts).
"""

from __future__ import annotations

import base64
import html
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCRIPTS = Path(__file__).resolve().parent

# --- Dark Nightscape RPG Palette ---
C = {
    "void": "#0b0a12",
    "deep": "#110f1d",
    "panel": "#151226",
    "card": "#1b1730",
    "white": "#f5f2eb",
    "ivory": "#f5f4ef",
    "muted": "#9b97b8",
    "dim": "#4c4669",
    "grid": "#2a2444",
    "lavender": "#a78bfa",
    "periwinkle": "#8b80f9",
    "sky": "#7dd3fc",
    "rose": "#f472b6",
    "crimson": "#fb7185",
    "mint": "#86efac",
    "amber": "#fcd34d",
    "gold": "#d5a45c",
}

FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_SANS = "'Plus Jakarta Sans', 'Segoe UI', system-ui, -apple-system, sans-serif"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def load_undip_data_uri() -> str:
    for name in ("undip_emblem.png", "undip_logo.png"):
        p = SCRIPTS / name
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f"data:image/png;base64,{b64}"
    raise FileNotFoundError("Missing UNDIP emblem PNG in scripts/")


def svg_wrap(width: int, height: int, label: str, defs: str, styles: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">\n'
        f"  <title>{esc(label)}</title>\n"
        f"  <defs>\n{defs}\n  </defs>\n"
        f"  <style>\n"
        f"    text {{ font-family: {FONT_MONO}; }}\n"
        f"    .sans {{ font-family: {FONT_SANS}; }}\n"
        f"    @media (prefers-reduced-motion: reduce) {{\n"
        f"      * {{ animation: none !important; transition: none !important; }}\n"
        f"    }}\n"
        f"{styles}\n"
        f"  </style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def common_bg_defs(uid: str) -> str:
    return f"""    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090810"/>
      <stop offset="52%" stop-color="#141028"/>
      <stop offset="100%" stop-color="#0c0a16"/>
    </linearGradient>
    <radialGradient id="{uid}-nebula-l" cx="20%" cy="26%" r="58%">
      <stop offset="0%" stop-color="{C['lavender']}" stop-opacity="0.24"/>
      <stop offset="65%" stop-color="{C['periwinkle']}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{C['void']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-nebula-r" cx="84%" cy="76%" r="54%">
      <stop offset="0%" stop-color="{C['sky']}" stop-opacity="0.19"/>
      <stop offset="65%" stop-color="{C['rose']}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{C['void']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C['lavender']}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{C['sky']}" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="{C['white']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{C['lavender']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-vscan" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{C['sky']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{C['lavender']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{C['sky']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="{uid}-dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="1" fill="{C['white']}" opacity="0.075"/>
    </pattern>
    <pattern id="{uid}-scan" width="4" height="6" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="4" y2="0" stroke="{C['white']}" stroke-width="0.6" opacity="0.028"/>
    </pattern>"""


def rpg_box(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = C["void"],
    border: str = C["white"],
    outer_w: float = 2.5,
    inset: float = 5.0,
    radius: float = 2.0,
    fill_opacity: float = 0.94,
    corners: bool = False,
    corner_col: str = C["lavender"],
) -> str:
    ticks = ""
    if corners:
        t = 8
        ticks = (
            f'\n    <path d="M {x-1} {y+t} L {x-1} {y-1} L {x+t} {y-1} '
            f'M {x+w-t} {y-1} L {x+w+1} {y-1} L {x+w+1} {y+t} '
            f'M {x-1} {y+h-t} L {x-1} {y+h+1} L {x+t} {y+h+1} '
            f'M {x+w-t} {y+h+1} L {x+w+1} {y+h+1} L {x+w+1} {y+h-t}" '
            f'fill="none" stroke="{corner_col}" stroke-width="2" opacity="0.95"/>'
        )
    return (
        f'  <g class="rpg-box">\n'
        f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
        f'fill="{fill}" fill-opacity="{fill_opacity}" stroke="{border}" stroke-width="{outer_w}"/>\n'
        f'    <rect x="{x + inset}" y="{y + inset}" width="{w - inset * 2}" height="{h - inset * 2}" '
        f'rx="{max(0.0, radius - 1)}" fill="none" stroke="{border}" stroke-width="1" opacity="0.65"/>'
        f"{ticks}\n"
        f"  </g>"
    )


def star4(cx: float, cy: float, r: float, fill: str = C["white"], opacity: float = 0.9, cls: str = "") -> str:
    ir = r * 0.28
    pts = [
        (cx, cy - r),
        (cx + ir, cy - ir),
        (cx + r, cy),
        (cx + ir, cy + ir),
        (cx, cy + r),
        (cx - ir, cy + ir),
        (cx - r, cy),
        (cx - ir, cy - ir),
    ]
    pstr = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    c_attr = f' class="{cls}" style="transform-origin: {cx:.1f}px {cy:.1f}px;"' if cls else ""
    return f'<polygon points="{pstr}" fill="{fill}" opacity="{opacity}"{c_attr}/>'


def black_lightbulb(cx: float, top_y: float, cord_len: float, scale: float = 1.0, sway_cls: str = "sway") -> str:
    """Swinging black lightbulb with softly pulsing eerie aura rings."""
    by = top_y + cord_len
    return f"""  <g class="{sway_cls}" style="transform-origin: {cx}px {top_y}px;">
    <line x1="{cx}" y1="{top_y}" x2="{cx}" y2="{by}" stroke="{C['white']}" stroke-width="{1.6 * scale:.2f}" opacity="0.78"/>
    <g transform="translate({cx}, {by}) scale({scale})">
      <circle cx="0" cy="34" r="46" fill="{C['lavender']}" opacity="0.12">
        <animate attributeName="r" values="38;50;38" dur="3.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.08;0.18;0.08" dur="3.6s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="34" r="30" fill="{C['sky']}" opacity="0.1">
        <animate attributeName="r" values="26;34;26" dur="2.8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="34" r="22" fill="none" stroke="{C['white']}" stroke-width="0.9" opacity="0.28">
        <animate attributeName="r" values="22;44" dur="3.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.35;0" dur="3.2s" repeatCount="indefinite"/>
      </circle>
      <rect x="-7" y="0" width="14" height="10" rx="2" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.8"/>
      <line x1="-6" y1="4" x2="6" y2="4" stroke="{C['white']}" stroke-width="1" opacity="0.7"/>
      <line x1="-6" y1="7.5" x2="6" y2="7.5" stroke="{C['white']}" stroke-width="1" opacity="0.7"/>
      <path d="M -8 10 C -19 15 -22 28 -18 40 C -14 50 -7 54 0 54 C 7 54 14 50 18 40 C 22 28 19 15 8 10 Z"
            fill="#050409" stroke="{C['white']}" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M -4 14 L -3 28 L 0 24 L 3 28 L 4 14" fill="none" stroke="{C['white']}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">
        <animate attributeName="opacity" values="0.65;1;0.75;0.95;0.65" dur="2.4s" repeatCount="indefinite"/>
      </path>
      <path d="M -12 24 C -13 30 -11 36 -8 40" fill="none" stroke="{C['white']}" stroke-width="1.3" opacity="0.5" stroke-linecap="round"/>
    </g>
  </g>"""


def electric_guitar_svg(tx: float, ty: float, scale: float = 1.0, rot: float = 18.0, animated: bool = True, notes: bool = True) -> str:
    """
    Animated Strat-style electric guitar with 6 dynamically plucked vibrating strings,
    glowing pickup shimmer, radiating amp waves, and floating musical notes.
    """
    str_xs = [-4.8, -2.9, -1.0, 1.0, 2.9, 4.8]
    strings = []
    for idx, sx in enumerate(str_xs):
        col = C["sky"] if idx < 3 else C["lavender"]
        sw = 0.72 + idx * 0.08
        if animated:
            amp = 1.85 if idx % 2 == 0 else -1.85
            d0 = f"M {sx:.1f} -66 Q {sx:.1f} 4 {sx:.1f} 72"
            d1 = f"M {sx:.1f} -66 Q {sx + amp:.1f} 4 {sx:.1f} 72"
            d2 = f"M {sx:.1f} -66 Q {sx - amp:.1f} 4 {sx:.1f} 72"
            dur = f"{0.95 + idx * 0.18:.2f}s"
            strings.append(
                f'      <path d="{d0}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" opacity="0.95">\n'
                f'        <animate attributeName="d" values="{d0};{d1};{d2};{d0}" dur="{dur}" repeatCount="indefinite"/>\n'
                f"      </path>"
            )
        else:
            strings.append(f'      <line x1="{sx:.1f}" y1="-66" x2="{sx:.1f}" y2="72" stroke="{col}" stroke-width="{sw:.2f}" opacity="0.9"/>')

    pegs = "\n".join(
        f'      <circle cx="-11.5" cy="{-74 - i * 4.6:.1f}" r="1.7" fill="{C["white"]}"/>'
        for i in range(6)
    )
    frets = "\n".join(
        f'      <line x1="-6.8" y1="{fy}" x2="6.8" y2="{fy}" stroke="{C["white"]}" stroke-width="0.7" opacity="0.38"/>'
        for fy in (-56, -44, -32, -20, -8, 4, 15)
    )
    waves = ""
    if animated:
        waves = f"""      <path d="M 32 44 Q 42 56 32 68" fill="none" stroke="{C['sky']}" stroke-width="1.6" stroke-linecap="round">
        <animate attributeName="opacity" values="0.1;0.95;0.1" dur="1.6s" repeatCount="indefinite"/>
      </path>
      <path d="M 40 36 Q 54 56 40 76" fill="none" stroke="{C['lavender']}" stroke-width="1.4" stroke-linecap="round">
        <animate attributeName="opacity" values="0.05;0.88;0.05" dur="1.6s" begin="0.35s" repeatCount="indefinite"/>
      </path>
      <path d="M 48 28 Q 66 56 48 84" fill="none" stroke="{C['rose']}" stroke-width="1.1" stroke-linecap="round">
        <animate attributeName="opacity" values="0;0.7;0" dur="1.6s" begin="0.7s" repeatCount="indefinite"/>
      </path>"""
        if notes:
            waves += f"""
      <g>
        <text x="-38" y="28" fill="{C['sky']}" font-size="14" font-weight="800">♪
          <animate attributeName="y" values="36;6" dur="2.8s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0;0.95;0" dur="2.8s" repeatCount="indefinite"/>
        </text>
        <text x="34" y="10" fill="{C['rose']}" font-size="13" font-weight="800">♫
          <animate attributeName="y" values="18;-18" dur="3.2s" begin="1.1s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0;0.9;0" dur="3.2s" begin="1.1s" repeatCount="indefinite"/>
        </text>
        <text x="-32" y="-12" fill="{C['amber']}" font-size="11" font-weight="800">♪
          <animate attributeName="y" values="-6;-38" dur="2.6s" begin="0.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0;0.85;0" dur="2.6s" begin="0.6s" repeatCount="indefinite"/>
        </text>
      </g>"""

    return f"""  <g transform="translate({tx}, {ty}) rotate({rot}) scale({scale})">
    <ellipse cx="0" cy="48" rx="36" ry="46" fill="{C['lavender']}" opacity="0.14">
      <animate attributeName="opacity" values="0.08;0.2;0.08" dur="3s" repeatCount="indefinite"/>
    </ellipse>
    <path d="M -6 -66 L -9 -98 C -9 -105 -1 -108 4 -103 C 8 -99 7 -86 6 -66 Z"
          fill="{C['card']}" stroke="{C['white']}" stroke-width="1.8" stroke-linejoin="round"/>
    {pegs}
    <rect x="-6.8" y="-66" width="13.6" height="86" rx="1.2" fill="#151226" stroke="{C['white']}" stroke-width="1.6"/>
    <line x1="-6.8" y1="-66" x2="6.8" y2="-66" stroke="{C['amber']}" stroke-width="2"/>
    {frets}
    <path d="M -7 20
             C -10 10 -18 8 -21 15
             C -24 22 -16 32 -18 42
             C -20 52 -30 62 -28 77
             C -26 92 -12 99 1 99
             C 15 99 27 91 28 75
             C 29 61 21 53 20 43
             C 19 35 26 29 24 22
             C 21 16 14 20 7 24 Z"
          fill="#0d0b1a" stroke="{C['white']}" stroke-width="2.1" stroke-linejoin="round"/>
    <path d="M -14 29 C -14 40 -17 50 -14 62 C -10 72 4 76 16 70 C 18 58 14 44 12 31 Z"
          fill="{C['card']}" stroke="{C['lavender']}" stroke-width="1.1" opacity="0.88"/>
    <rect x="-9" y="31" width="18" height="4.8" rx="2.2" fill="{C['white']}" opacity="0.92"/>
    <rect x="-9" y="44" width="18" height="4.8" rx="2.2" fill="{C['white']}" opacity="0.92"/>
    <rect x="-9" y="57" width="18" height="4.8" rx="2.2" fill="{C['sky']}" transform="rotate(-7 0 59)">
      <animate attributeName="opacity" values="0.7;1;0.7" dur="1.8s" repeatCount="indefinite"/>
    </rect>
    <rect x="-10" y="70" width="20" height="7" rx="1.5" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.3"/>
    <circle cx="13" cy="67" r="2.6" fill="{C['white']}"/>
    <circle cx="16" cy="75" r="2.6" fill="{C['white']}"/>
    <circle cx="11" cy="82" r="2.6" fill="{C['rose']}"/>
    {"".join(strings)}
    {waves}
  </g>"""


def undip_crest_medallion(cx: float, cy: float, radius: float, undip_uri: str, uid: str) -> str:
    """
    Warm Ivory (#f5f4ef) circular backing plate with Muted Gold (#d5a45c) rim
    plus slowly rotating starlight halo ring so the official UNDIP crest stays crystal sharp.
    """
    img_size = radius * 1.68
    ix = cx - img_size / 2
    iy = cy - img_size / 2
    return f"""  <g>
    <circle cx="{cx}" cy="{cy}" r="{radius + 7:.1f}" fill="{C['gold']}" opacity="0.14">
      <animate attributeName="opacity" values="0.08;0.2;0.08" dur="3.8s" repeatCount="indefinite"/>
    </circle>
    <g style="transform-origin: {cx}px {cy}px;" class="spin-slow">
      <circle cx="{cx}" cy="{cy}" r="{radius + 3.5:.1f}" fill="none" stroke="{C['lavender']}" stroke-width="1.1" stroke-dasharray="4 4" opacity="0.75"/>
      <circle cx="{cx + radius + 3.5:.1f}" cy="{cy}" r="1.8" fill="{C['sky']}"/>
      <circle cx="{cx - radius - 3.5:.1f}" cy="{cy}" r="1.8" fill="{C['gold']}"/>
    </g>
    <circle cx="{cx}" cy="{cy}" r="{radius:.1f}" fill="{C['ivory']}" stroke="{C['gold']}" stroke-width="2.1"/>
    <circle cx="{cx}" cy="{cy}" r="{radius - 2.6:.1f}" fill="none" stroke="#142b27" stroke-width="0.7" opacity="0.22"/>
    <image href="{undip_uri}" x="{ix:.1f}" y="{iy:.1f}" width="{img_size:.1f}" height="{img_size:.1f}" preserveAspectRatio="xMidYMid meet" clip-path="url(#{uid}-undip-clip)"/>
  </g>"""


def pill(x: float, y: float, text: str, accent: str, height: float = 28, font_size: float = 12.5, cls: str = "", pulse_dot: bool = False) -> tuple[str, float]:
    w = max(68.0, len(text) * (font_size * 0.63) + 34.0)
    c_attr = f' class="{cls}"' if cls else ""
    dot_anim = ' class="pdot"' if pulse_dot else ""
    svg = (
        f'  <g{c_attr}>\n'
        f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{height}" rx="2" '
        f'fill="{C["void"]}" stroke="{C["white"]}" stroke-width="1.2" stroke-opacity="0.78"/>\n'
        f'    <circle cx="{x + 12:.1f}" cy="{y + height / 2:.1f}" r="3.4" fill="{accent}"{dot_anim}/>\n'
        f'    <text x="{x + 22:.1f}" y="{y + height / 2 + 4.2:.1f}" fill="{C["white"]}" '
        f'font-size="{font_size}" font-weight="600">{esc(text)}</text>\n'
        f"  </g>"
    )
    return svg, w


# =====================================================================
# 1. FULL-MOTION HEADER BANNER (Desktop 1200x348 & Mobile 480x546)
# =====================================================================
def build_header_desktop() -> str:
    defs = common_bg_defs("hdr") + f"""
    <linearGradient id="hdr-title-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C['lavender']}"/>
      <stop offset="50%" stop-color="{C['sky']}"/>
      <stop offset="100%" stop-color="{C['rose']}"/>
    </linearGradient>
    <clipPath id="hdr-clip"><rect width="1200" height="348" rx="10"/></clipPath>"""

    styles = """    .sway { animation: sway 4.8s ease-in-out infinite; }
    .neb { animation: nebd 10s ease-in-out infinite alternate; }
    .tw1 { animation: tws 2.4s ease-in-out infinite; }
    .tw2 { animation: tws 3.3s ease-in-out infinite 0.9s; }
    .tw3 { animation: tws 2.9s ease-in-out infinite 0.4s; }
    .tri { animation: trib 1.0s ease-in-out infinite; }
    .gfloat { animation: gf 4.2s ease-in-out infinite; }
    .sweep-top { opacity: 0; animation: swp 4.4s ease-in-out infinite both; }
    .sweep-bot { opacity: 0; animation: swp 4.4s ease-in-out infinite 2.2s reverse both; }
    .shoot1 { opacity: 0; animation: sht1 5.5s linear infinite both; }
    .shoot2 { opacity: 0; animation: sht2 7.2s linear infinite 2.4s both; }
    .shoot3 { opacity: 0; animation: sht3 8.4s linear infinite 4.1s both; }
    .hw { animation: hwave 6s linear infinite; }
    .cur { animation: cr 0.95s steps(2, start) infinite; }
    @keyframes sway { 0%, 100% { transform: rotate(-3.2deg); } 50% { transform: rotate(3.2deg); } }
    @keyframes nebd { 0% { transform: translate(0px, 0px) scale(1); } 100% { transform: translate(16px, -8px) scale(1.05); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.22; transform: scale(0.68); } }
    @keyframes trib { 0%, 100% { transform: translateY(0px); opacity: 1; } 50% { transform: translateY(4px); opacity: 0.55; } }
    @keyframes gf { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-7px); } }
    @keyframes swp { 0% { transform: translateX(-260px); opacity: 0; } 15% { opacity: 0.95; } 85% { opacity: 0.95; } 100% { transform: translateX(740px); opacity: 0; } }
    @keyframes sht1 { 0%, 62% { transform: translate(0px, 0px); opacity: 0; } 68% { opacity: 0.95; } 84% { transform: translate(-220px, 86px); opacity: 0; } 100% { opacity: 0; } }
    @keyframes sht2 { 0%, 68% { transform: translate(0px, 0px); opacity: 0; } 74% { opacity: 0.85; } 90% { transform: translate(-180px, 68px); opacity: 0; } 100% { opacity: 0; } }
    @keyframes sht3 { 0%, 70% { transform: translate(0px, 0px); opacity: 0; } 76% { opacity: 0.8; } 92% { transform: translate(-200px, 76px); opacity: 0; } 100% { opacity: 0; } }
    @keyframes hwave { from { transform: translateX(0px); } to { transform: translateX(-240px); } }
    @keyframes cr { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }"""

    stars = [
        (68, 56, 8.0, C["white"], "tw1"),
        (138, 276, 5.8, C["lavender"], "tw2"),
        (246, 62, 5.4, C["sky"], "tw3"),
        (962, 54, 6.6, C["white"], "tw2"),
        (1144, 74, 6.2, C["rose"], "tw3"),
        (1134, 274, 6.8, C["sky"], "tw2"),
        (974, 296, 5.2, C["amber"], "tw1"),
        (48, 198, 5.0, C["rose"], "tw3"),
        (216, 128, 4.2, C["sky"], "tw2"),
        (48, 304, 4.4, C["mint"], "tw1"),
        (1158, 184, 4.5, C["amber"], "tw3"),
    ]
    star_svg = "\n  ".join(star4(x, y, r, col, 0.96, cls) for x, y, r, col, cls in stars)

    # Flowing background harmonic wave along bottom horizon
    wpts = " ".join(
        f"{'M' if x == 0 else 'L'} {x} {316 + math.sin((x / 240.0) * 2 * math.pi) * 6:.1f}"
        for x in range(0, 1681, 20)
    )

    body = f"""  <g clip-path="url(#hdr-clip)">
    <rect width="1200" height="348" fill="url(#hdr-bg)"/>
    <g class="neb">
      <rect width="1200" height="348" fill="url(#hdr-nebula-l)"/>
      <rect width="1200" height="348" fill="url(#hdr-nebula-r)"/>
    </g>
    <rect width="1200" height="348" fill="url(#hdr-dots)"/>
    <rect width="1200" height="348" fill="url(#hdr-scan)"/>
    <rect x="8" y="8" width="1184" height="332" rx="6" fill="none" stroke="{C['dim']}" stroke-width="1.1" stroke-dasharray="4 6" opacity="0.72"/>

    <!-- 3 Staggered Shooting Stars -->
    <line x1="940" y1="20" x2="1015" y2="-10" stroke="{C['sky']}" stroke-width="1.8" stroke-linecap="round" class="shoot1"/>
    <line x1="420" y1="18" x2="482" y2="-6" stroke="{C['lavender']}" stroke-width="1.5" stroke-linecap="round" class="shoot2"/>
    <line x1="1150" y1="108" x2="1212" y2="82" stroke="{C['rose']}" stroke-width="1.4" stroke-linecap="round" class="shoot3"/>

    <!-- Subtle Flowing Horizon Sound Wave -->
    <path d="{wpts}" fill="none" stroke="{C['lavender']}" stroke-width="1.3" opacity="0.28" class="hw"/>

    {star_svg}

    <!-- Hanging Black Lightbulb on Left -->
    {black_lightbulb(144, 0, 96, 1.18, "sway")}
    <ellipse cx="144" cy="276" rx="52" ry="7.5" fill="{C['lavender']}" opacity="0.16">
      <animate attributeName="rx" values="46;56;46" dur="4.8s" repeatCount="indefinite"/>
    </ellipse>
    <text x="144" y="300" text-anchor="middle" fill="{C['muted']}" font-size="10.5" letter-spacing="2.4">NIGHT SKY</text>

    <!-- Main RPG Dialogue Box with Dual Light-Sweep Shimmer -->
    {rpg_box(254, 92, 688, 194, fill=C['void'], border=C['white'], outer_w=2.8, inset=6, corners=True)}
    <clipPath id="hdr-box-clip"><rect x="254" y="92" width="688" height="194"/></clipPath>
    <g clip-path="url(#hdr-box-clip)">
      <rect x="254" y="92" width="230" height="3.2" fill="url(#hdr-shimmer)" class="sweep-top"/>
      <rect x="254" y="283" width="230" height="3.0" fill="url(#hdr-shimmer)" class="sweep-bot"/>
    </g>

    <!-- Floating Speaker Name Tag -->
    {rpg_box(278, 62, 204, 40, fill=C['void'], border=C['white'], outer_w=2.4, inset=4)}
    <text x="380" y="87" text-anchor="middle" fill="{C['white']}" font-size="15" font-weight="700" letter-spacing="2.6">WIDYATAMAX</text>

    <circle cx="814" cy="118" r="3.2" fill="{C['mint']}">
      <animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="918" y="122" text-anchor="end" fill="{C['muted']}" font-size="10.5" letter-spacing="1.4">SEMARANG - ID</text>

    <text x="292" y="150" fill="{C['white']}" font-size="38" font-weight="800" letter-spacing="2.2" class="sans">REZA WIDYA UTAMA</text>
    <rect x="292" y="160" width="180" height="2.6" rx="1.3" fill="url(#hdr-title-accent)">
      <animate attributeName="width" values="150;220;150" dur="4.2s" repeatCount="indefinite"/>
    </rect>
    <text x="294" y="190" fill="{C['lavender']}" font-size="15.5" font-weight="600" letter-spacing="0.4">Software Developer · Creative Motion &amp; 3D · Builder</text>
    <line x1="292" y1="208" x2="906" y2="208" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4"/>
    <text x="294" y="238" fill="{C['white']}" font-size="14.5" opacity="0.95">▸ Welcome to my corner of GitHub. Turning ideas into practical software.</text>
    <text x="312" y="261" fill="{C['sky']}" font-size="13.5" opacity="0.94">Web · Desktop · Android · Clean interfaces · Electric guitar after hours</text>
    <rect x="878" y="249" width="7.5" height="13" fill="{C['lavender']}" class="cur"/>

    <!-- Bouncing RPG Continue Triangle -->
    <polygon points="910,252 924,252 917,264" fill="{C['white']}" class="tri"/>

    <!-- Right Side: Full-Motion Electric Guitar with Vibrating Strings, Amp Waves & Floating Music Notes -->
    <g class="gfloat">
      {electric_guitar_svg(1062, 186, scale=1.08, rot=19.0, animated=True, notes=True)}
    </g>
  </g>"""

    return svg_wrap(1200, 348, "Reza Widya Utama - @WidyatamaX Full-Motion Profile Header with Electric Guitar", defs, styles, body)


def build_header_mobile() -> str:
    defs = common_bg_defs("hdrm") + f"""
    <linearGradient id="hdrm-title-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C['lavender']}"/>
      <stop offset="50%" stop-color="{C['sky']}"/>
      <stop offset="100%" stop-color="{C['rose']}"/>
    </linearGradient>
    <clipPath id="hdrm-clip"><rect width="480" height="546" rx="10"/></clipPath>"""

    styles = """    .sway { animation: sway 4.8s ease-in-out infinite; }
    .tw1 { animation: tws 2.5s ease-in-out infinite; }
    .tw2 { animation: tws 3.4s ease-in-out infinite 0.9s; }
    .tri { animation: trib 1.0s ease-in-out infinite; }
    .gfloat { animation: gf 4.2s ease-in-out infinite; }
    .shoot { animation: sht 6.0s linear infinite; }
    @keyframes sway { 0%, 100% { transform: rotate(-3deg); } 50% { transform: rotate(3deg); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.22; transform: scale(0.68); } }
    @keyframes trib { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(4px); } }
    @keyframes gf { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-6px); } }
    @keyframes sht { 0%, 66% { transform: translate(0px, 0px); opacity: 0; } 72% { opacity: 0.95; } 88% { transform: translate(-150px, 64px); opacity: 0; } 100% { opacity: 0; } }"""

    stars = [
        (52, 62, 6.5, C["white"], "tw1"),
        (426, 76, 7.5, C["lavender"], "tw2"),
        (82, 174, 5.0, C["sky"], "tw2"),
        (414, 184, 5.4, C["rose"], "tw1"),
        (64, 518, 5.0, C["amber"], "tw1"),
        (416, 522, 6.0, C["sky"], "tw2"),
    ]
    star_svg = "\n  ".join(star4(x, y, r, col, 0.95, cls) for x, y, r, col, cls in stars)

    body = f"""  <g clip-path="url(#hdrm-clip)">
    <rect width="480" height="546" fill="url(#hdrm-bg)"/>
    <rect width="480" height="546" fill="url(#hdrm-nebula-l)"/>
    <rect width="480" height="546" fill="url(#hdrm-nebula-r)"/>
    <rect width="480" height="546" fill="url(#hdrm-dots)"/>
    <rect width="480" height="546" fill="url(#hdrm-scan)"/>
    <rect x="8" y="8" width="464" height="530" rx="6" fill="none" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="4 6" opacity="0.7"/>

    <line x1="420" y1="24" x2="472" y2="2" stroke="{C['sky']}" stroke-width="1.6" stroke-linecap="round" class="shoot"/>
    {star_svg}
    {black_lightbulb(164, 0, 78, 1.12, "sway")}
    <ellipse cx="164" cy="180" rx="44" ry="6" fill="{C['lavender']}" opacity="0.16"/>

    <g class="gfloat">
      {electric_guitar_svg(324, 114, scale=0.72, rot=22.0, animated=True, notes=True)}
    </g>

    {rpg_box(24, 240, 432, 256, fill=C['void'], border=C['white'], outer_w=2.6, inset=5.5, corners=True)}
    {rpg_box(42, 212, 194, 38, fill=C['void'], border=C['white'], outer_w=2.2, inset=4)}
    <text x="139" y="236" text-anchor="middle" fill="{C['white']}" font-size="14" font-weight="700" letter-spacing="2.2">WIDYATAMAX</text>

    <text x="48" y="294" fill="{C['white']}" font-size="30" font-weight="800" letter-spacing="1.2" class="sans">REZA WIDYA</text>
    <text x="48" y="328" fill="{C['white']}" font-size="30" font-weight="800" letter-spacing="1.2" class="sans">UTAMA</text>
    <rect x="48" y="338" width="124" height="2.4" rx="1.2" fill="url(#hdrm-title-accent)">
      <animate attributeName="width" values="104;156;104" dur="4s" repeatCount="indefinite"/>
    </rect>
    <text x="48" y="366" fill="{C['lavender']}" font-size="13.5" font-weight="600">Software Developer · Motion &amp; 3D</text>
    <text x="48" y="386" fill="{C['sky']}" font-size="13" font-weight="600">Web · Desktop · Android</text>
    <line x1="48" y1="404" x2="432" y2="404" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4"/>
    <text x="48" y="432" fill="{C['white']}" font-size="13" opacity="0.92">▸ Turning ideas into practical software.</text>
    <text x="64" y="454" fill="{C['muted']}" font-size="12.5">Clean interfaces · Electric guitar</text>
    <text x="64" y="474" fill="{C['muted']}" font-size="12.5">Semarang, Indonesia</text>

    <polygon points="424,466 438,466 431,478" fill="{C['white']}" class="tri"/>
  </g>"""

    return svg_wrap(480, 546, "Reza Widya Utama - Mobile Full-Motion Profile Header", defs, styles, body)


# =====================================================================
# 2. SOCIAL / CONTACT RPG BUTTONS (Bouncing Cursor + Shimmer Sweep)
# =====================================================================
def build_social_btn(width: int, label: str, accent: str, icon_svg: str) -> str:
    styles = """    .arr { animation: arb 1.2s ease-in-out infinite; }
    .sh { animation: sh 3.8s ease-in-out infinite; }
    .bar { animation: bp 2.4s ease-in-out infinite; }
    @keyframes arb { 0%, 100% { transform: translateX(0px); opacity: 1; } 50% { transform: translateX(3px); opacity: 0.55; } }
    @keyframes sh { 0% { transform: translateX(-90px); opacity: 0; } 25% { opacity: 0.45; } 75% { opacity: 0.45; } 100% { transform: translateX(340px); opacity: 0; } }
    @keyframes bp { 0%, 100% { opacity: 0.95; } 50% { opacity: 0.45; } }"""
    defs = f"""    <clipPath id="b-c"><rect x="4" y="4" width="{width - 8}" height="40" rx="2"/></clipPath>
    <linearGradient id="b-s" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>"""
    body = f"""  {rpg_box(2, 2, width - 4, 44, fill=C['void'], border=C['white'], outer_w=2, inset=4, radius=2)}
  <g clip-path="url(#b-c)"><rect x="0" y="4" width="82" height="40" fill="url(#b-s)" class="sh"/></g>
  <rect x="7" y="39" width="{width - 14}" height="2.6" fill="{accent}" class="bar"/>
  <text x="15" y="29" fill="{accent}" font-size="13.5" font-weight="700" class="arr">▸</text>
  <g transform="translate(32, 13)">{icon_svg}</g>
  <text x="58" y="28.5" fill="{C['white']}" font-size="12.5" font-weight="700" letter-spacing="0.4">{esc(label)}</text>"""
    return svg_wrap(width, 48, label, defs, styles, body)


# =====================================================================
# 3. FULL-MOTION SECTION HEADERS & DUAL-COMET DIVIDERS
# =====================================================================
def build_section_header(title: str, chapter: str, accent: str, mobile: bool = False) -> str:
    w = 480 if mobile else 1200
    h = 64 if mobile else 74
    box_w = min(305, max(180, len(title) * 14 + 72)) if mobile else max(240, len(title) * 16 + 96)
    box_y = 10 if mobile else 12
    box_h = 44 if mobile else 50
    mid_y = h / 2
    fs = 15 if mobile else 17

    line_x1 = 18 + box_w + 14
    line_x2 = w - (88 if mobile else 126)

    styles = """    .cur { animation: arb 1.15s ease-in-out infinite; }
    .dash { animation: df 6s linear infinite; }
    .tw { animation: tws 2.4s ease-in-out infinite; }
    @keyframes arb { 0%, 100% { transform: translateX(0px); opacity: 1; } 50% { transform: translateX(3.5px); opacity: 0.45; } }
    @keyframes df { from { stroke-dashoffset: 0; } to { stroke-dashoffset: -100; } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.3; transform: scale(0.7); } }"""

    body = f"""  <rect width="{w}" height="{h}" fill="none"/>
  {rpg_box(16, box_y, box_w, box_h, fill=C['void'], border=C['white'], outer_w=2.2, inset=4.5)}
  <rect x="21" y="{box_y + box_h - 6.5}" width="{box_w - 10}" height="2.4" fill="{accent}">
    <animate attributeName="opacity" values="0.5;1;0.5" dur="2.6s" repeatCount="indefinite"/>
  </rect>
  <text x="34" y="{mid_y + 5.5:.1f}" fill="{accent}" font-size="{fs}" font-weight="700" class="cur">▸</text>
  <text x="54" y="{mid_y + 5.5:.1f}" fill="{C['white']}" font-size="{fs}" font-weight="800" letter-spacing="2.2">{esc(title)}</text>

  <line x1="{line_x1}" y1="{mid_y:.1f}" x2="{line_x2}" y2="{mid_y:.1f}" stroke="{C['dim']}" stroke-width="1.5" stroke-dasharray="5 5" class="dash"/>
  <!-- Glowing comet pulse travelling along the section divider line -->
  <circle cx="{line_x1}" cy="{mid_y:.1f}" r="3.2" fill="{accent}">
    <animate attributeName="cx" values="{line_x1};{line_x2}" dur="3.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" dur="3.6s" repeatCount="indefinite"/>
  </circle>
  {star4(line_x1 + 10, mid_y, 6.0, accent, 0.96, "tw")}
  {star4(line_x2 - 8, mid_y, 5.4, C['white'], 0.9, "tw")}

  <text x="{w - 20}" y="{mid_y + 4.5:.1f}" text-anchor="end" fill="{C['muted']}" font-size="12" font-weight="700" letter-spacing="1.8">{esc(chapter)}</text>"""

    return svg_wrap(w, h, title, "", styles, body)


def build_divider(mobile: bool = False) -> str:
    w = 480 if mobile else 1200
    h = 30 if mobile else 36
    mid_x = w / 2
    mid_y = h / 2
    styles = f"""    .df {{ animation: df 7s linear infinite; }}
    .tw1 {{ animation: tws 2.2s ease-in-out infinite; }}
    .spin-c {{ animation: spc 10s linear infinite; transform-origin: {mid_x:.1f}px {mid_y:.1f}px; }}
    @keyframes df {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -80; }} }}
    @keyframes tws {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.25; transform: scale(0.7); }} }}
    @keyframes spc {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}"""

    body = f"""  <line x1="28" y1="{mid_y}" x2="{mid_x - 42}" y2="{mid_y}" stroke="{C['dim']}" stroke-width="1.2" stroke-dasharray="4 6" class="df"/>
  <line x1="{mid_x + 42}" y1="{mid_y}" x2="{w - 28}" y2="{mid_y}" stroke="{C['dim']}" stroke-width="1.2" stroke-dasharray="4 6" class="df"/>
  <!-- Opposing shooting light orbs meeting at the center star -->
  <circle cx="28" cy="{mid_y}" r="2.8" fill="{C['sky']}">
    <animate attributeName="cx" values="28;{mid_x - 42:.1f}" dur="3.0s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;0" dur="3.0s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{w - 28}" cy="{mid_y}" r="2.8" fill="{C['rose']}">
    <animate attributeName="cx" values="{w - 28};{mid_x + 42:.1f}" dur="3.0s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;0" dur="3.0s" repeatCount="indefinite"/>
  </circle>
  {star4(mid_x - 22, mid_y, 4.6, C['lavender'], 0.92, "tw1")}
  <g class="spin-c">{star4(mid_x, mid_y, 7.6, C['white'], 0.98)}</g>
  {star4(mid_x + 22, mid_y, 4.6, C['sky'], 0.92, "tw1")}"""
    return svg_wrap(w, h, "Animated Starlight Divider", "", styles, body)


# =====================================================================
# 4. FULL-MOTION COZY CODING DESK (assets/desk.svg, 460x300)
#    Live Typing Laptop + Amp EQ Bars + Wagging Cat Tail + Window Shooting Star + UNDIP Halo
# =====================================================================
def build_desk(undip_uri: str) -> str:
    defs = common_bg_defs("desk") + f"""
    <radialGradient id="desk-lamp-glow" cx="50%" cy="35%" r="55%">
      <stop offset="0%" stop-color="{C['lavender']}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{C['void']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="desk-undip-clip"><circle cx="68" cy="78" r="23"/></clipPath>
    <clipPath id="desk-win-clip"><rect x="304" y="54" width="114" height="84" rx="2"/></clipPath>"""

    styles = """    .sway { animation: sway 4.6s ease-in-out infinite; }
    .spin-slow { animation: sp 18s linear infinite; }
    .steam1 { animation: steam 2.3s ease-in-out infinite; }
    .steam2 { animation: steam 2.3s ease-in-out infinite 0.8s; }
    .steam3 { animation: steam 2.3s ease-in-out infinite 1.5s; }
    .zzz1 { animation: zzz 2.8s ease-in-out infinite; }
    .zzz2 { animation: zzz 2.8s ease-in-out infinite 0.85s; }
    .zzz3 { animation: zzz 2.8s ease-in-out infinite 1.7s; }
    .cur { animation: cur 0.85s steps(2, start) infinite; }
    .led { animation: ld 1.5s ease-in-out infinite; }
    .cat-b { animation: cb 3.0s ease-in-out infinite; transform-origin: 42px 38px; }
    .tail { animation: twag 2.6s ease-in-out infinite; transform-origin: 70px 34px; }
    .tw { animation: tws 2.6s ease-in-out infinite; }
    .wshoot { animation: ws 5.2s linear infinite; }
    @keyframes sway { 0%, 100% { transform: rotate(-2.8deg); } 50% { transform: rotate(2.8deg); } }
    @keyframes sp { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes steam { 0% { opacity: 0; transform: translateY(4px); } 45% { opacity: 0.82; } 100% { opacity: 0; transform: translateY(-10px); } }
    @keyframes zzz { 0% { opacity: 0; transform: translate(0px, 4px); } 45% { opacity: 0.95; } 100% { opacity: 0; transform: translate(8px, -12px); } }
    @keyframes cur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    @keyframes ld { 0%, 100% { opacity: 1; } 50% { opacity: 0.2; } }
    @keyframes cb { 0%, 100% { transform: scaleY(1); } 50% { transform: scaleY(1.06); } }
    @keyframes twag { 0%, 100% { transform: rotate(-6deg); } 50% { transform: rotate(10deg); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.25; transform: scale(0.7); } }
    @keyframes ws { 0%, 62% { transform: translate(0px, 0px); opacity: 0; } 68% { opacity: 0.95; } 85% { transform: translate(-84px, 38px); opacity: 0; } 100% { opacity: 0; } }"""

    body = f"""  <rect width="460" height="300" rx="8" fill="url(#desk-bg)"/>
  <rect width="460" height="300" rx="8" fill="url(#desk-nebula-l)"/>
  <rect width="460" height="300" rx="8" fill="url(#desk-dots)"/>
  <rect width="460" height="300" rx="8" fill="url(#desk-scan)"/>
  {rpg_box(6, 6, 448, 288, fill=C['void'], border=C['white'], outer_w=2.4, inset=5, fill_opacity=0.68)}

  <ellipse cx="222" cy="148" rx="164" ry="96" fill="url(#desk-lamp-glow)">
    <animate attributeName="opacity" values="0.7;1;0.7" dur="4.6s" repeatCount="indefinite"/>
  </ellipse>

  <!-- Top scene bar -->
  <line x1="14" y1="36" x2="446" y2="36" stroke="{C['white']}" stroke-width="1" opacity="0.45"/>
  <text x="26" y="26" fill="{C['muted']}" font-size="10.5" letter-spacing="1.6">▸ ROOM // DESK.SCENE</text>
  <text x="434" y="26" text-anchor="end" fill="{C['lavender']}" font-size="10.5">✦ FOCUSED</text>

  <!-- Fixed UNDIP Wall Medallion with Rotating Starlight Halo -->
  <circle cx="68" cy="49" r="1.8" fill="{C['white']}" opacity="0.65"/>
  <line x1="68" y1="51" x2="68" y2="55" stroke="{C['white']}" stroke-width="1" opacity="0.5"/>
  {undip_crest_medallion(68, 78, 24.5, undip_uri, "desk")}

  <!-- Electric Guitar Mounted Cleanly on Wall + Floating Music Note -->
  <g transform="translate(154, 82) rotate(16) scale(0.36)">
    <path d="M -6 -66 L -9 -98 C -9 -105 -1 -108 4 -103 C 8 -99 7 -86 6 -66 Z"
          fill="{C['card']}" stroke="{C['white']}" stroke-width="2.4" stroke-linejoin="round"/>
    <rect x="-6.8" y="-66" width="13.6" height="86" rx="1.2" fill="#151226" stroke="{C['white']}" stroke-width="2.2"/>
    <path d="M -7 20 C -10 10 -18 8 -21 15 C -24 22 -16 32 -18 42 C -20 52 -30 62 -28 77 C -26 92 -12 99 1 99 C 15 99 27 91 28 75 C 29 61 21 53 20 43 C 19 35 26 29 24 22 C 21 16 14 20 7 24 Z"
          fill="#0d0b1a" stroke="{C['white']}" stroke-width="2.6" stroke-linejoin="round"/>
    <path d="M -14 29 C -14 40 -17 50 -14 62 C -10 72 4 76 16 70 C 18 58 14 44 12 31 Z"
          fill="{C['card']}" stroke="{C['lavender']}" stroke-width="1.5" opacity="0.9"/>
    <rect x="-9" y="32" width="18" height="5" rx="2" fill="{C['white']}"/>
    <rect x="-9" y="45" width="18" height="5" rx="2" fill="{C['white']}"/>
    <rect x="-9" y="58" width="18" height="5" rx="2" fill="{C['sky']}"/>
    <rect x="-10" y="70" width="20" height="7" rx="1.5" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.8"/>
    <line x1="-3.5" y1="-66" x2="-3.5" y2="72" stroke="{C['sky']}" stroke-width="1.2"/>
    <line x1="0" y1="-66" x2="0" y2="72" stroke="{C['white']}" stroke-width="1.2"/>
    <line x1="3.5" y1="-66" x2="3.5" y2="72" stroke="{C['lavender']}" stroke-width="1.2"/>
  </g>
  <text x="176" y="74" fill="{C['sky']}" font-size="10" font-weight="800">♪
    <animate attributeName="y" values="80;56" dur="3.0s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.9;0" dur="3.0s" repeatCount="indefinite"/>
  </text>

  <!-- Night Sky Window with Shooting Star & Twinkling Stars -->
  <rect x="304" y="54" width="114" height="84" rx="2" fill="#0b0818" stroke="{C['white']}" stroke-width="1.6"/>
  <g clip-path="url(#desk-win-clip)">
    <line x1="406" y1="62" x2="424" y2="54" stroke="{C['sky']}" stroke-width="1.4" stroke-linecap="round" class="wshoot"/>
    {star4(326, 74, 4.4, C['white'], 0.94, "tw")}
    {star4(390, 72, 3.8, C['lavender'], 0.9, "tw")}
    {star4(336, 120, 3.4, C['sky'], 0.88, "tw")}
    <circle cx="386" cy="116" r="14" fill="{C['amber']}" opacity="0.12">
      <animate attributeName="opacity" values="0.06;0.18;0.06" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    <path d="M 388 106 A 11 11 0 1 0 396 123 A 8.5 8.5 0 1 1 388 106 Z" fill="{C['amber']}" opacity="0.92"/>
  </g>
  <line x1="361" y1="54" x2="361" y2="138" stroke="{C['white']}" stroke-width="1" opacity="0.48"/>
  <line x1="304" y1="96" x2="418" y2="96" stroke="{C['white']}" stroke-width="1" opacity="0.48"/>

  <!-- Mini Hanging Black Lightbulb -->
  {black_lightbulb(228, 36, 34, 0.56, "sway")}

  <!-- Desk Surface + Breathing Screen Glow -->
  <ellipse cx="118" cy="214" rx="70" ry="5.5" fill="{C['lavender']}" opacity="0.22">
    <animate attributeName="opacity" values="0.14;0.32;0.14" dur="2.4s" repeatCount="indefinite"/>
  </ellipse>
  <rect x="24" y="214" width="412" height="14" rx="2" fill="{C['card']}" stroke="{C['white']}" stroke-width="1.8"/>
  <rect x="38" y="228" width="12" height="50" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.4"/>
  <rect x="410" y="228" width="12" height="50" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.4"/>

  <!-- Open Laptop with Live Typing Animated Code Lines -->
  <g transform="translate(52, 128)">
    <rect x="0" y="0" width="118" height="76" rx="4" fill="{C['lavender']}" opacity="0.18"/>
    <rect x="6" y="6" width="106" height="68" rx="3" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.8"/>
    <rect x="12" y="12" width="94" height="56" rx="1" fill="#080612" stroke="{C['dim']}" stroke-width="1"/>
    <rect x="18" y="19" width="32" height="3.5" rx="1" fill="{C['lavender']}"/>
    <rect x="54" y="19" width="22" height="3.5" rx="1" fill="{C['sky']}">
      <animate attributeName="width" values="0;26;26;0" dur="3.6s" repeatCount="indefinite"/>
    </rect>
    <rect x="24" y="28" width="46" height="3.5" rx="1" fill="{C['white']}" opacity="0.85">
      <animate attributeName="width" values="10;52;52;10" dur="4.2s" repeatCount="indefinite"/>
    </rect>
    <rect x="24" y="37" width="28" height="3.5" rx="1" fill="{C['mint']}"/>
    <rect x="56" y="37" width="34" height="3.5" rx="1" fill="{C['rose']}">
      <animate attributeName="width" values="4;38;38;4" dur="3.2s" repeatCount="indefinite"/>
    </rect>
    <rect x="18" y="46" width="40" height="3.5" rx="1" fill="{C['sky']}">
      <animate attributeName="width" values="14;64;64;14" dur="3.9s" repeatCount="indefinite"/>
    </rect>
    <rect x="18" y="55" width="20" height="3.5" rx="1" fill="{C['lavender']}"/>
    <rect x="42" y="54" width="6" height="6" fill="{C['white']}" class="cur"/>
    <path d="M 0 74 L 118 74 L 128 86 L -10 86 Z" fill="{C['card']}" stroke="{C['white']}" stroke-width="1.8" stroke-linejoin="round"/>
  </g>

  <!-- Mini Desktop Guitar Amp with Live Mini EQ Bars & Power LED -->
  <g transform="translate(194, 186)">
    <rect x="0" y="4" width="34" height="24" rx="2" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.6"/>
    <rect x="4" y="11" width="26" height="13" rx="1" fill="{C['void']}" stroke="{C['dim']}" stroke-width="1"/>
    <!-- Live mini EQ bars inside amp grill -->
    <rect x="7" y="16" width="3" height="6" fill="{C['sky']}">
      <animate attributeName="height" values="2;9;3;8;2" dur="1.1s" repeatCount="indefinite"/>
      <animate attributeName="y" values="20;13;19;14;20" dur="1.1s" repeatCount="indefinite"/>
    </rect>
    <rect x="12" y="14" width="3" height="8" fill="{C['lavender']}">
      <animate attributeName="height" values="8;3;10;4;8" dur="0.95s" repeatCount="indefinite"/>
      <animate attributeName="y" values="14;19;12;18;14" dur="0.95s" repeatCount="indefinite"/>
    </rect>
    <rect x="17" y="15" width="3" height="7" fill="{C['rose']}">
      <animate attributeName="height" values="3;9;4;7;3" dur="1.25s" repeatCount="indefinite"/>
      <animate attributeName="y" values="19;13;18;15;19" dur="1.25s" repeatCount="indefinite"/>
    </rect>
    <rect x="22" y="17" width="3" height="5" fill="{C['mint']}">
      <animate attributeName="height" values="6;2;8;3;6" dur="1.05s" repeatCount="indefinite"/>
      <animate attributeName="y" values="16;20;14;19;16" dur="1.05s" repeatCount="indefinite"/>
    </rect>
    <circle cx="8" cy="7.5" r="1.3" fill="{C['amber']}"/>
    <circle cx="14" cy="7.5" r="1.3" fill="{C['sky']}"/>
    <circle cx="28" cy="7.5" r="1.7" fill="{C['mint']}" class="led"/>
  </g>

  <!-- Red Sketchbook -->
  <g transform="translate(236, 196)">
    <rect x="0" y="5" width="44" height="13" rx="1.5" fill="{C['crimson']}" stroke="{C['white']}" stroke-width="1.5"/>
    <line x1="6" y1="5" x2="6" y2="18" stroke="{C['white']}" stroke-width="1.2"/>
    <line x1="12" y1="11" x2="36" y2="11" stroke="{C['white']}" stroke-width="1" opacity="0.72"/>
  </g>

  <!-- Coffee Mug + 3 Wisps of Rising Steam -->
  <g transform="translate(290, 182)">
    <path d="M 6 -4 C 3 -10 9 -14 6 -20" fill="none" stroke="{C['white']}" stroke-width="1.3" stroke-linecap="round" class="steam1"/>
    <path d="M 12 -2 C 9 -9 15 -13 12 -19" fill="none" stroke="{C['sky']}" stroke-width="1.3" stroke-linecap="round" class="steam2"/>
    <path d="M 18 -5 C 15 -11 21 -15 18 -21" fill="none" stroke="{C['lavender']}" stroke-width="1.1" stroke-linecap="round" class="steam3"/>
    <rect x="0" y="4" width="22" height="28" rx="3" fill="{C['void']}" stroke="{C['white']}" stroke-width="1.8"/>
    <path d="M 22 10 C 30 10 30 24 22 24" fill="none" stroke="{C['white']}" stroke-width="1.8"/>
    <rect x="4" y="13" width="14" height="5" fill="{C['lavender']}" opacity="0.75"/>
  </g>

  <!-- Sleeping Black Cat: Breathing Chest + Swishing Tail + Floating Zzz -->
  <g transform="translate(332, 174)">
    <ellipse cx="42" cy="38" rx="42" ry="6" fill="{C['lavender']}" opacity="0.24"/>
    <path d="M 70 34 C 85 32 87 19 76 17" fill="none" stroke="{C['white']}" stroke-width="2" stroke-linecap="round" class="tail"/>
    <g class="cat-b">
      <path d="M 12 38 C 8 22 22 12 42 12 C 62 12 74 22 72 38 Z" fill="#050409" stroke="{C['white']}" stroke-width="1.9" stroke-linejoin="round"/>
      <circle cx="24" cy="24" r="13" fill="#050409" stroke="{C['white']}" stroke-width="1.9"/>
      <polygon points="14,15 16,5 22,12" fill="#050409" stroke="{C['white']}" stroke-width="1.7" stroke-linejoin="round"/>
      <polygon points="26,12 32,5 34,15" fill="#050409" stroke="{C['white']}" stroke-width="1.7" stroke-linejoin="round"/>
      <path d="M 17 24 Q 20 21 22 24" fill="none" stroke="{C['white']}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M 26 24 Q 29 21 31 24" fill="none" stroke="{C['white']}" stroke-width="1.4" stroke-linecap="round"/>
      <circle cx="24" cy="28" r="1.2" fill="{C['rose']}"/>
    </g>
    <text x="38" y="4" fill="{C['white']}" font-size="10" font-weight="700" class="zzz1">z</text>
    <text x="48" y="-5" fill="{C['lavender']}" font-size="11.5" font-weight="700" class="zzz2">z</text>
    <text x="58" y="-14" fill="{C['sky']}" font-size="13" font-weight="700" class="zzz3">Z</text>
  </g>

  <text x="230" y="264" text-anchor="middle" fill="{C['muted']}" font-size="11">waiting for something to ship...</text>"""

    return svg_wrap(460, 300, "Full-motion coding desk with UNDIP crest, electric guitar, live laptop code, amp EQ, coffee, and sleeping cat", defs, styles, body)


# =====================================================================
# 5. FULL-MOTION RPG STATUS WINDOW / NEOFETCH (Desktop 1200x430 & Mobile 480x820)
#    Bobbing Island + Liquid Shimmer HEART/JUICE Bars + CRT Scan + Swatch Wave
# =====================================================================
NEO_ROWS = [
    ("NAME", "Reza Widya Utama (Publisher: Widyatama)", C["white"]),
    ("HANDLE", "@WidyatamaX", C["lavender"]),
    ("ROLE", "Software Developer · Creative Motion & 3D", C["sky"]),
    ("ACADEMIC", "Animal Science (S1) - FPP UNDIP, Sem. 5", C["amber"]),
    ("PLATFORMS", "Web (PWA) · Desktop (Tauri v2) · Android (Capacitor)", C["white"]),
    ("LANGUAGES", "TypeScript · Rust · Python · JavaScript · Java", C["white"]),
    ("CREATIVE", "After Effects · Premiere Pro · Blender", C["rose"]),
    ("AI AGENTS", "Gemini · Antigravity · OpenCode · Hermes", C["lavender"]),
    ("HOBBY", "Electric Guitar & Coffee ✦", C["mint"]),
    ("LOCATION", "Semarang, Indonesia", C["amber"]),
]

NEO_ROWS_MOBILE = [
    ("NAME", "Reza Widya Utama", C["white"]),
    ("HANDLE", "@WidyatamaX", C["lavender"]),
    ("ROLE", "Software Dev · Motion & 3D", C["sky"]),
    ("ACADEMIC", "Animal Science - UNDIP S5", C["amber"]),
    ("PLATFORMS", "PWA · Tauri v2 · Capacitor", C["white"]),
    ("LANGUAGES", "TS · Rust · Python · JS", C["white"]),
    ("CREATIVE", "AE · Premiere · Blender", C["rose"]),
    ("AI AGENTS", "Gemini · Antigravity · OpenCode · Hermes", C["lavender"]),
    ("HOBBY", "Electric Guitar ✦", C["mint"]),
    ("LOCATION", "Semarang, Indonesia", C["amber"]),
]


def status_card_svg(x: float, y: float, w: float, h: float, uid: str) -> str:
    cx = x + w / 2
    bar_w = w - 68
    return f"""  <g>
    {rpg_box(x, y, w, h, fill=C['void'], border=C['white'], outer_w=2.4, inset=5, corners=True)}
    <rect x="{x + 12}" y="{y + 12}" width="{w - 24}" height="32" rx="1" fill="#1e2246" stroke="{C['sky']}" stroke-width="1.3"/>
    <text x="{cx}" y="{y + 33}" text-anchor="middle" fill="{C['sky']}" font-size="13.5" font-weight="800" letter-spacing="2.6">FOCUSED</text>

    <rect x="{x + 18}" y="{y + 54}" width="{w - 36}" height="178" rx="2" fill="#0b0918" stroke="{C['white']}" stroke-width="1.8"/>
    <rect x="{x + 23}" y="{y + 59}" width="{w - 46}" height="168" fill="none" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4"/>
    <circle cx="{cx}" cy="{y + 135}" r="64" fill="{C['lavender']}" opacity="0.1"/>
    {star4(x + 48, y + 86, 5.2, C['white'], 0.94, 'tw1')}
    {star4(x + w - 48, y + 92, 6.2, C['lavender'], 0.94, 'tw2')}
    {star4(x + 62, y + 188, 4.4, C['sky'], 0.9, 'tw2')}
    {star4(x + w - 58, y + 182, 4.6, C['rose'], 0.9, 'tw1')}

    {black_lightbulb(cx, y + 59, 34, 0.86, "sway")}
    <!-- Gently floating island + cat + code glyph -->
    <g class="isle">
      <path d="M {cx - 64} {y + 194} Q {cx} {y + 182} {cx + 64} {y + 194} L {cx + 46} {y + 210} L {cx - 46} {y + 210} Z"
            fill="{C['card']}" stroke="{C['white']}" stroke-width="1.4"/>
      <circle cx="{cx + 22}" cy="{y + 181}" r="6.5" fill="#050409" stroke="{C['white']}" stroke-width="1.3"/>
      <polygon points="{cx + 16},{y + 177} {cx + 18},{y + 170} {cx + 21},{y + 175}" fill="#050409" stroke="{C['white']}" stroke-width="1.1"/>
      <polygon points="{cx + 23},{y + 175} {cx + 26},{y + 170} {cx + 28},{y + 177}" fill="#050409" stroke="{C['white']}" stroke-width="1.1"/>
      <text x="{cx - 24}" y="{y + 186}" fill="{C['lavender']}" font-size="10.5" font-weight="700">&lt;/&gt;</text>
    </g>

    <!-- HEART bar with animated liquid shimmer -->
    <path d="M {x + 26} {y + 258} C {x + 26} {y + 253} {x + 33} {y + 253} {x + 33} {y + 258} C {x + 33} {y + 253} {x + 40} {y + 253} {x + 40} {y + 258} C {x + 40} {y + 264} {x + 33} {y + 268} {x + 33} {y + 268} C {x + 33} {y + 268} {x + 26} {y + 264} {x + 26} {y + 258} Z" fill="{C['crimson']}" class="hp"/>
    <clipPath id="{uid}-hb"><rect x="{x + 50}" y="{y + 252}" width="{bar_w - 4}" height="14"/></clipPath>
    <rect x="{x + 48}" y="{y + 250}" width="{bar_w}" height="18" rx="1" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.5"/>
    <rect x="{x + 50}" y="{y + 252}" width="{bar_w - 4}" height="14" fill="{C['crimson']}" opacity="0.92"/>
    <g clip-path="url(#{uid}-hb)">
      <rect x="{x + 50}" y="{y + 252}" width="64" height="14" fill="{C['white']}" opacity="0.32" class="bsh1"/>
    </g>
    <text x="{x + 56}" y="{y + 263}" fill="{C['void']}" font-size="10.5" font-weight="800">HEART</text>
    <text x="{x + 44 + bar_w}" y="{y + 263}" text-anchor="end" fill="{C['void']}" font-size="10.5" font-weight="800">100/100</text>

    <!-- JUICE bar with animated liquid shimmer -->
    <path d="M {x + 33} {y + 280} C {x + 33} {y + 280} {x + 40} {y + 289} {x + 40} {y + 293} A 7 7 0 0 1 {x + 26} {y + 293} C {x + 26} {y + 289} {x + 33} {y + 280} {x + 33} {y + 280} Z" fill="{C['sky']}" class="hp"/>
    <clipPath id="{uid}-jb"><rect x="{x + 50}" y="{y + 282}" width="{bar_w - 4}" height="14"/></clipPath>
    <rect x="{x + 48}" y="{y + 280}" width="{bar_w}" height="18" rx="1" fill="{C['deep']}" stroke="{C['white']}" stroke-width="1.5"/>
    <rect x="{x + 50}" y="{y + 282}" width="{bar_w - 4}" height="14" fill="{C['sky']}" opacity="0.92"/>
    <g clip-path="url(#{uid}-jb)">
      <rect x="{x + 50}" y="{y + 282}" width="64" height="14" fill="{C['white']}" opacity="0.32" class="bsh2"/>
    </g>
    <text x="{x + 56}" y="{y + 293}" fill="{C['void']}" font-size="10.5" font-weight="800">JUICE</text>
    <text x="{x + 44 + bar_w}" y="{y + 293}" text-anchor="end" fill="{C['void']}" font-size="10.5" font-weight="800">99/99</text>

    <line x1="{x + 18}" y1="{y + 314}" x2="{x + w - 18}" y2="{y + 314}" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4"/>
    <text x="{x + 22}" y="{y + 338}" fill="{C['muted']}" font-size="11.5" font-weight="700">LVL. 2026</text>
    <text x="{x + w - 22}" y="{y + 338}" text-anchor="end" fill="{C['lavender']}" font-size="11.5" font-weight="700">DEVELOPER</text>
  </g>"""


def build_neofetch_desktop() -> str:
    defs = common_bg_defs("neo")
    styles = """    .sway { animation: sway 4.8s ease-in-out infinite; }
    .tw1 { animation: tws 2.5s ease-in-out infinite; }
    .tw2 { animation: tws 3.4s ease-in-out infinite 0.9s; }
    .hp { animation: hp 1.8s ease-in-out infinite; }
    .cur { animation: cur 0.95s steps(2, start) infinite; }
    .isle { animation: isl 3.8s ease-in-out infinite; }
    .bsh1 { animation: bsh 3.2s linear infinite; }
    .bsh2 { animation: bsh 3.2s linear infinite 1.6s; }
    .tscan { animation: tsc 5.5s linear infinite; }
    .sw0 { animation: swv 2.4s ease-in-out infinite 0.0s; }
    .sw1 { animation: swv 2.4s ease-in-out infinite 0.2s; }
    .sw2 { animation: swv 2.4s ease-in-out infinite 0.4s; }
    .sw3 { animation: swv 2.4s ease-in-out infinite 0.6s; }
    .sw4 { animation: swv 2.4s ease-in-out infinite 0.8s; }
    .sw5 { animation: swv 2.4s ease-in-out infinite 1.0s; }
    .sw6 { animation: swv 2.4s ease-in-out infinite 1.2s; }
    .sw7 { animation: swv 2.4s ease-in-out infinite 1.4s; }
    @keyframes sway { 0%, 100% { transform: rotate(-2.5deg); } 50% { transform: rotate(2.5deg); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.22; transform: scale(0.7); } }
    @keyframes hp { 0%, 100% { opacity: 1; } 50% { opacity: 0.42; } }
    @keyframes cur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    @keyframes isl { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
    @keyframes bsh { 0% { transform: translateX(-80px); } 100% { transform: translateX(300px); } }
    @keyframes tsc { 0% { transform: translateY(-30px); } 100% { transform: translateY(390px); } }
    @keyframes swv { 0%, 100% { transform: translateY(0px); opacity: 0.78; } 50% { transform: translateY(-4px); opacity: 1; } }"""

    rows_svg = []
    for i, (k, v, col) in enumerate(NEO_ROWS):
        ry = 110 + i * 26.5
        rows_svg.append(
            f'  <text x="412" y="{ry:.1f}" fill="{C["lavender"]}" font-size="13.5" font-weight="700">{esc(k)}</text>\n'
            f'  <text x="536" y="{ry:.1f}" fill="{C["dim"]}" font-size="13.5">:</text>\n'
            f'  <text x="556" y="{ry:.1f}" fill="{col}" font-size="13.5" font-weight="600">{esc(v)}</text>'
        )

    swatches = [C["white"], C["lavender"], C["periwinkle"], C["sky"], C["mint"], C["amber"], C["rose"], C["crimson"]]
    swatch_svg = "\n  ".join(
        f'<rect x="{412 + idx * 34}" y="382" width="26" height="12" rx="1.5" fill="{col}" class="sw{idx}"/>'
        for idx, col in enumerate(swatches)
    )

    body = f"""  <rect width="1200" height="430" rx="10" fill="url(#neo-bg)"/>
  <rect width="1200" height="430" rx="10" fill="url(#neo-nebula-l)"/>
  <rect width="1200" height="430" rx="10" fill="url(#neo-nebula-r)"/>
  <rect width="1200" height="430" rx="10" fill="url(#neo-dots)"/>
  <rect width="1200" height="430" rx="10" fill="url(#neo-scan)"/>

  {status_card_svg(26, 26, 332, 378, "neo")}

  {rpg_box(380, 26, 794, 378, fill=C['void'], border=C['white'], outer_w=2.4, inset=5, corners=True)}
  <clipPath id="neo-term-c"><rect x="386" y="32" width="782" height="366"/></clipPath>
  <g clip-path="url(#neo-term-c)">
    <rect x="386" y="32" width="782" height="28" fill="url(#neo-vscan)" class="tscan"/>
  </g>

  <text x="412" y="62" fill="{C['sky']}" font-size="14" font-weight="700">▸ reza@widyatamax</text>
  <text x="582" y="62" fill="{C['muted']}" font-size="13.5">~  status --all</text>
  <rect x="716" y="49" width="8" height="14" fill="{C['lavender']}" class="cur"/>
  <text x="1146" y="62" text-anchor="end" fill="{C['muted']}" font-size="11.5" letter-spacing="1.5">[NIGHTSCAPE OS]</text>
  <line x1="406" y1="78" x2="1148" y2="78" stroke="{C['dim']}" stroke-width="1.2" stroke-dasharray="4 4"/>

  {"".join(rows_svg)}

  {swatch_svg}
  <text x="1146" y="392" text-anchor="end" fill="{C['muted']}" font-size="11">SEMARANG // DEC 2026</text>"""

    return svg_wrap(1200, 430, "Full-motion status window and Neofetch for Reza Widya Utama", defs, styles, body)


def build_neofetch_mobile() -> str:
    defs = common_bg_defs("neom")
    styles = """    .sway { animation: sway 4.8s ease-in-out infinite; }
    .tw1 { animation: tws 2.5s ease-in-out infinite; }
    .tw2 { animation: tws 3.4s ease-in-out infinite 0.9s; }
    .hp { animation: hp 1.8s ease-in-out infinite; }
    .isle { animation: isl 3.8s ease-in-out infinite; }
    .bsh1 { animation: bsh 3.2s linear infinite; }
    .bsh2 { animation: bsh 3.2s linear infinite 1.6s; }
    @keyframes sway { 0%, 100% { transform: rotate(-2.5deg); } 50% { transform: rotate(2.5deg); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.22; transform: scale(0.7); } }
    @keyframes hp { 0%, 100% { opacity: 1; } 50% { opacity: 0.42; } }
    @keyframes isl { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
    @keyframes bsh { 0% { transform: translateX(-80px); } 100% { transform: translateX(380px); } }"""

    rows_svg = []
    for i, (k, v, col) in enumerate(NEO_ROWS_MOBILE):
        ry = 486 + i * 28.5
        vfs = 11.0 if len(v) > 30 else 12.5
        rows_svg.append(
            f'  <text x="42" y="{ry:.1f}" fill="{C["lavender"]}" font-size="12.5" font-weight="700">{esc(k)}</text>\n'
            f'  <text x="138" y="{ry:.1f}" fill="{C["dim"]}" font-size="12.5">:</text>\n'
            f'  <text x="152" y="{ry:.1f}" fill="{col}" font-size="{vfs}" font-weight="600">{esc(v)}</text>'
        )

    swatches = [C["white"], C["lavender"], C["periwinkle"], C["sky"], C["mint"], C["amber"], C["rose"], C["crimson"]]
    swatch_svg = "\n  ".join(
        f'<rect x="{42 + idx * 32}" y="776" width="24" height="11" rx="1.5" fill="{col}"/>'
        for idx, col in enumerate(swatches)
    )

    body = f"""  <rect width="480" height="820" rx="10" fill="url(#neom-bg)"/>
  <rect width="480" height="820" rx="10" fill="url(#neom-nebula-l)"/>
  <rect width="480" height="820" rx="10" fill="url(#neom-dots)"/>

  {status_card_svg(24, 22, 432, 368, "neom")}

  {rpg_box(24, 410, 432, 390, fill=C['void'], border=C['white'], outer_w=2.4, inset=5, corners=True)}
  <text x="42" y="444" fill="{C['sky']}" font-size="13" font-weight="700">▸ reza@widyatamax ~ status</text>
  <line x1="40" y1="458" x2="440" y2="458" stroke="{C['dim']}" stroke-width="1.1" stroke-dasharray="4 4"/>
  {"".join(rows_svg)}
  {swatch_svg}"""

    return svg_wrap(480, 820, "Mobile full-motion status window for Reza Widya Utama", defs, styles, body)


# =====================================================================
# 6. FULL-MOTION HIROYKI-STYLE PROJECT & R&D VAULT CARDS (388x236 each)
# =====================================================================
def build_project_openformu() -> str:
    defs = common_bg_defs("pof")
    styles = """    .led { animation: ld 1.6s ease-in-out infinite; }
    .cv { stroke-dasharray: 340; animation: cv 3.8s ease-in-out infinite; }
    .swp { animation: sw 4.2s ease-in-out infinite; }
    .ar { animation: arb 1.2s ease-in-out infinite; }
    @keyframes ld { 0%, 100% { opacity: 1; } 50% { opacity: 0.22; } }
    @keyframes cv { 0% { stroke-dashoffset: 340; } 48%, 82% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -340; } }
    @keyframes sw { 0% { transform: translateX(-140px); opacity: 0; } 20% { opacity: 0.8; } 80% { opacity: 0.8; } 100% { transform: translateX(420px); opacity: 0; } }
    @keyframes arb { 0%, 100% { transform: translateX(0px); } 50% { transform: translateX(3px); } }"""

    body = f"""  <clipPath id="pof-c"><rect width="388" height="236" rx="8"/></clipPath>
  <g clip-path="url(#pof-c)">
    <rect width="388" height="236" fill="url(#pof-bg)"/>
    <rect width="388" height="236" fill="url(#pof-dots)"/>
    {rpg_box(6, 6, 376, 224, fill=C['void'], border=C['white'], outer_w=2.1, inset=4.5, corners=True, corner_col=C['mint'])}
    <rect x="6" y="6" width="130" height="2.8" fill="url(#pof-shimmer)" class="swp"/>

    <rect x="24" y="24" width="154" height="21" rx="2" fill="{C['deep']}" stroke="{C['mint']}" stroke-width="1"/>
    <circle cx="36" cy="34.5" r="3.2" fill="{C['mint']}" class="led"/>
    <text x="46" y="38.2" fill="{C['mint']}" font-size="9.5" font-weight="700">PUBLIC · LIVE v1.4.2</text>
    <text x="362" y="38" text-anchor="end" fill="{C['muted']}" font-size="9.5">MS STORE</text>

    <text x="24" y="78" fill="{C['white']}" font-size="22" font-weight="800" class="sans">OpenFormu</text>
    <text x="24" y="100" fill="{C['muted']}" font-size="11.5">Offline-first livestock ration optimizer</text>
    <text x="24" y="116" fill="{C['muted']}" font-size="11.5">with HiGHS WASM &amp; 350+ local feeds.</text>

    <!-- Live Animated Convergence Curve + Travelling Solver Node + Mini Bars -->
    <rect x="24" y="128" width="340" height="58" rx="2" fill="{C['deep']}" stroke="{C['dim']}" stroke-width="1"/>
    <text x="36" y="143" fill="{C['sky']}" font-size="9.2" font-weight="700">▸ HIGHS WASM LP SOLVER (1e-6)</text>
    <path d="M 36 168 C 95 166 150 154 215 151 C 275 148 315 145 352 144" fill="none" stroke="{C['dim']}" stroke-width="1.2" stroke-dasharray="3 3"/>
    <path d="M 36 168 C 95 166 150 154 215 151 C 275 148 315 145 352 144" fill="none" stroke="{C['mint']}" stroke-width="2.2" stroke-linecap="round" class="cv"/>
    <circle r="3.4" fill="{C['amber']}">
      <animateMotion dur="3.8s" repeatCount="indefinite" path="M 36 168 C 95 166 150 154 215 151 C 275 148 315 145 352 144"/>
    </circle>
    <!-- Live mini ration balance bars -->
    <rect x="36" y="176" width="90" height="4" rx="1" fill="{C['mint']}">
      <animate attributeName="width" values="72;108;86;72" dur="3.4s" repeatCount="indefinite"/>
    </rect>
    <rect x="152" y="176" width="84" height="4" rx="1" fill="{C['sky']}">
      <animate attributeName="width" values="92;64;98;92" dur="3.4s" repeatCount="indefinite"/>
    </rect>
    <rect x="266" y="176" width="76" height="4" rx="1" fill="{C['lavender']}">
      <animate attributeName="width" values="60;86;70;60" dur="3.4s" repeatCount="indefinite"/>
    </rect>

    <text x="24" y="210" fill="{C['lavender']}" font-size="10.2" font-weight="700">Tauri v2 · Capacitor 8 · PWA</text>
    <text x="360" y="210" text-anchor="end" fill="{C['mint']}" font-size="10.5" font-weight="700" class="ar">OPEN -&gt;</text>
  </g>"""

    return svg_wrap(388, 236, "OpenFormu Live Animated Project Card", defs, styles, body)


def build_project_signal01() -> str:
    defs = common_bg_defs("ps1")
    styles = """    .br { animation: br 1.4s steps(2, start) infinite; }
    .ps { animation: ps 2.4s ease-in-out infinite; }
    .scn { animation: sc 3.6s linear infinite; }
    .glt { animation: gl 2.8s steps(3, end) infinite; }
    @keyframes br { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0.25; } }
    @keyframes ps { 0% { transform: translateX(-60px); } 100% { transform: translateX(350px); } }
    @keyframes sc { 0% { transform: translateY(-20px); } 100% { transform: translateY(240px); } }
    @keyframes gl { 0%, 88%, 100% { transform: translateX(0px); } 92% { transform: translateX(2.5px); } 96% { transform: translateX(-2px); } }"""

    bars = [10, 24, 34, 16, 38, 26, 14, 32, 22, 14, 30, 38, 20, 12, 28, 18]
    b_svgs = []
    for idx, bh in enumerate(bars):
        bx = 34 + idx * 20
        mh = max(6, bh // 3)
        dur = f"{0.75 + (idx % 5) * 0.16:.2f}s"
        col = C["sky"] if idx % 2 == 0 else C["lavender"]
        b_svgs.append(
            f'    <rect x="{bx}" y="{157 - bh/2:.1f}" width="6" height="{bh}" rx="1.5" fill="{col}" opacity="0.92">\n'
            f'      <animate attributeName="height" values="{mh};{bh};{mh}" dur="{dur}" repeatCount="indefinite"/>\n'
            f'      <animate attributeName="y" values="{157 - mh/2:.1f};{157 - bh/2:.1f};{157 - mh/2:.1f}" dur="{dur}" repeatCount="indefinite"/>\n'
            f"    </rect>"
        )

    body = f"""  <clipPath id="ps1-c"><rect width="388" height="236" rx="8"/></clipPath>
  <g clip-path="url(#ps1-c)">
    <rect width="388" height="236" fill="url(#ps1-bg)"/>
    <rect width="388" height="236" fill="url(#ps1-dots)"/>
    {rpg_box(6, 6, 376, 224, fill=C['void'], border=C['white'], outer_w=2.1, inset=4.5, corners=True, corner_col=C['crimson'])}
    <rect x="12" y="0" width="364" height="20" fill="url(#ps1-vscan)" class="scn"/>

    <rect x="24" y="24" width="196" height="21" rx="2" fill="{C['deep']}" stroke="{C['crimson']}" stroke-width="1"/>
    <circle cx="36" cy="34.5" r="3.2" fill="{C['crimson']}" class="br"/>
    <text x="46" y="38.2" fill="{C['crimson']}" font-size="9.5" font-weight="700">[SIGNAL_01 // REDACTED]</text>
    <text x="362" y="38" text-anchor="end" fill="{C['muted']}" font-size="9.5">LOCKED</text>

    <text x="24" y="78" fill="{C['white']}" font-size="20" font-weight="800" class="sans">Project</text>
    <g class="glt">
      <rect x="104" y="61" width="118" height="22" rx="2" fill="{C['white']}" class="br"/>
      <text x="163" y="75.5" text-anchor="middle" fill="{C['void']}" font-size="10.2" font-weight="800">[REDACTED]</text>
    </g>

    <text x="24" y="100" fill="{C['muted']}" font-size="11.5">Low-level Rust audio DSP &amp; 100% offline</text>
    <text x="24" y="116" fill="{C['muted']}" font-size="11.5">musician toolkit (Windows &amp; Android).</text>

    <!-- Live 16-Bar Rust Audio DSP Equalizer + Dual Vibrating Electric Guitar Strings -->
    <rect x="24" y="128" width="340" height="58" rx="2" fill="{C['deep']}" stroke="{C['dim']}" stroke-width="1"/>
    {"".join(b_svgs)}
    <path d="M 30 153 Q 194 153 358 153" fill="none" stroke="{C['white']}" stroke-width="1.3" opacity="0.85">
      <animate attributeName="d" values="M 30 153 Q 194 142 358 153;M 30 153 Q 194 164 358 153;M 30 153 Q 194 142 358 153" dur="1.15s" repeatCount="indefinite"/>
    </path>
    <path d="M 30 161 Q 194 161 358 161" fill="none" stroke="{C['rose']}" stroke-width="1.1" opacity="0.72">
      <animate attributeName="d" values="M 30 161 Q 194 171 358 161;M 30 161 Q 194 151 358 161;M 30 161 Q 194 171 358 161" dur="1.45s" repeatCount="indefinite"/>
    </path>

    <!-- Encrypted progress bar -->
    <clipPath id="ps1-p"><rect x="24" y="196" width="340" height="8" rx="1"/></clipPath>
    <rect x="24" y="196" width="340" height="8" rx="1" fill="{C['deep']}" stroke="{C['dim']}" stroke-width="1"/>
    <g clip-path="url(#ps1-p)">
      <rect x="24" y="196" width="230" height="8" fill="{C['lavender']}" opacity="0.7"/>
      <rect x="24" y="196" width="70" height="8" fill="{C['sky']}" class="ps"/>
    </g>
    <text x="24" y="219" fill="{C['muted']}" font-size="9.2">RUST REAL-TIME DSP · RELEASE UNANNOUNCED</text>
  </g>"""

    return svg_wrap(388, 236, "SIGNAL_01 REDACTED - Animated Rust Audio DSP Leak Card", defs, styles, body)


def build_project_signal02() -> str:
    defs = common_bg_defs("ps2")
    styles = """    .rad { animation: rd 4.2s linear infinite; transform-origin: 318px 158px; }
    .np1 { animation: np 1.8s ease-in-out infinite; }
    .np2 { animation: np 1.8s ease-in-out infinite 0.6s; }
    .np3 { animation: np 1.8s ease-in-out infinite 1.2s; }
    .scn { animation: sc 4.0s linear infinite; }
    @keyframes rd { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes np { 0%, 100% { opacity: 1; } 50% { opacity: 0.2; } }
    @keyframes sc { 0% { transform: translateY(-20px); } 100% { transform: translateY(240px); } }"""

    body = f"""  <clipPath id="ps2-c"><rect width="388" height="236" rx="8"/></clipPath>
  <g clip-path="url(#ps2-c)">
    <rect width="388" height="236" fill="url(#ps2-bg)"/>
    <rect width="388" height="236" fill="url(#ps2-dots)"/>
    {rpg_box(6, 6, 376, 224, fill=C['void'], border=C['white'], outer_w=2.1, inset=4.5, corners=True, corner_col=C['sky'])}
    <rect x="12" y="0" width="364" height="20" fill="url(#ps2-vscan)" class="scn"/>

    <rect x="24" y="24" width="204" height="21" rx="2" fill="{C['deep']}" stroke="{C['sky']}" stroke-width="1"/>
    <circle cx="36" cy="34.5" r="3.2" fill="{C['mint']}" class="np1"/>
    <text x="46" y="38.2" fill="{C['sky']}" font-size="9.5" font-weight="700">[SIGNAL_02 // IN THE LAB]</text>
    <text x="362" y="38" text-anchor="end" fill="{C['amber']}" font-size="9.5">WIP</text>

    <text x="24" y="78" fill="{C['white']}" font-size="20" font-weight="800" class="sans">Lab Prototypes</text>
    <text x="24" y="100" fill="{C['muted']}" font-size="11.5">Offline utilities, multi-agent AI</text>
    <text x="24" y="116" fill="{C['muted']}" font-size="11.5">orchestration &amp; strategic tools.</text>

    <circle cx="31" cy="142" r="3.2" fill="{C['mint']}" class="np1"/>
    <text x="42" y="145.5" fill="{C['white']}" font-size="11">Local-first utility engines</text>
    <circle cx="31" cy="164" r="3.2" fill="{C['lavender']}" class="np2"/>
    <text x="42" y="167.5" fill="{C['white']}" font-size="11">Multi-agent orchestration</text>
    <circle cx="31" cy="186" r="3.2" fill="{C['sky']}" class="np3"/>
    <text x="42" y="189.5" fill="{C['white']}" font-size="11">Interactive strategic tools</text>

    <!-- Live Rotating Radar with Expanding Target Ping Ripples -->
    <circle cx="318" cy="158" r="38" fill="{C['deep']}" stroke="{C['dim']}" stroke-width="1.2"/>
    <circle cx="318" cy="158" r="24" fill="none" stroke="{C['dim']}" stroke-width="0.9" stroke-dasharray="2 3"/>
    <circle cx="318" cy="158" r="10" fill="none" stroke="{C['mint']}" stroke-width="0.9">
      <animate attributeName="r" values="6;36" dur="2.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <line x1="280" y1="158" x2="356" y2="158" stroke="{C['dim']}" stroke-width="0.8"/>
    <line x1="318" y1="120" x2="318" y2="196" stroke="{C['dim']}" stroke-width="0.8"/>
    <g class="rad">
      <path d="M 318 158 L 318 120 A 38 38 0 0 1 350 138 Z" fill="{C['mint']}" opacity="0.3"/>
      <line x1="318" y1="158" x2="318" y2="120" stroke="{C['mint']}" stroke-width="1.8"/>
    </g>
    <circle cx="336" cy="144" r="3.0" fill="{C['amber']}" class="np1"/>
    <circle cx="303" cy="172" r="2.8" fill="{C['sky']}" class="np2"/>
    <circle cx="334" cy="174" r="2.5" fill="{C['rose']}" class="np3"/>
    <circle cx="318" cy="158" r="2.6" fill="{C['white']}"/>

    <text x="24" y="214" fill="{C['amber']}" font-size="9.2" font-weight="700">[CLASSIFIED / WORK IN PROGRESS]</text>
  </g>"""

    return svg_wrap(388, 236, "SIGNAL_02 IN THE LAB - Animated Radar Prototype Card", defs, styles, body)


# =====================================================================
# 7. FULL-MOTION JOURNEY TIMELINE (Travelling Energy Comet + Expanding Ripples)
# =====================================================================
JOURNEY = [
    ("2026 · Q2", "Entered GitHub", "Started @WidyatamaX & explored", "offline-first cross-platform dev.", C["sky"]),
    ("2026 · NOV", "Shipped OpenFormu", "Built HiGHS WASM feed engine", "for Web, Desktop & Android.", C["mint"]),
    ("2026 · DEC", "Microsoft Store", "Published under Widyatama +", "expanded to Rust & 3D motion.", C["amber"]),
    ("NEXT", "In The Lab", "Rust audio DSP, multi-agent AI", "workflows & open-source craft.", C["rose"]),
]


def build_timeline_desktop() -> str:
    defs = common_bg_defs("tl")
    styles = """    .flow { animation: fl 6s linear infinite; }
    .sp { animation: sp 12s linear infinite; }
    @keyframes fl { from { stroke-dashoffset: 0; } to { stroke-dashoffset: -110; } }
    @keyframes sp { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }"""

    cards = []
    xs = [36, 326, 616, 906]
    cw = 258
    line_y = 66

    for idx, (date, title, l1, l2, col) in enumerate(JOURNEY):
        x = xs[idx]
        cx = x + cw / 2
        delay = f"{idx * 0.7:.1f}s"
        cards.append(f"""  <g>
    <circle cx="{cx:.1f}" cy="{line_y}" r="12" fill="none" stroke="{col}" stroke-width="1.4">
      <animate attributeName="r" values="12;24" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.75;0" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx:.1f}" cy="{line_y}" r="12" fill="{C['void']}" stroke="{col}" stroke-width="2.2"/>
    <g class="sp" style="transform-origin: {cx:.1f}px {line_y}px;">{star4(cx, line_y, 5.5, col, 1.0)}</g>
    <line x1="{cx:.1f}" y1="{line_y + 12}" x2="{cx:.1f}" y2="108" stroke="{col}" stroke-width="1.5" stroke-dasharray="3 3" class="flow"/>
    {rpg_box(x, 108, cw, 160, fill=C['void'], border=C['white'], outer_w=2.1, inset=4.5)}
    <rect x="{x + 14}" y="122" width="106" height="22" rx="2" fill="{C['card']}" stroke="{col}" stroke-width="1.2"/>
    <text x="{x + 67}" y="137" text-anchor="middle" fill="{col}" font-size="11" font-weight="700">{esc(date)}</text>
    <text x="{x + 16}" y="174" fill="{C['white']}" font-size="16" font-weight="800" class="sans">{esc(title)}</text>
    <text x="{x + 16}" y="204" fill="{C['muted']}" font-size="12">{esc(l1)}</text>
    <text x="{x + 16}" y="224" fill="{C['muted']}" font-size="12">{esc(l2)}</text>
    <rect x="{x + 14}" y="251" width="{cw - 28}" height="2.6" fill="{col}">
      <animate attributeName="opacity" values="0.4;1;0.4" dur="2.8s" begin="{delay}" repeatCount="indefinite"/>
    </rect>
  </g>""")

    body = f"""  <rect width="1200" height="296" rx="10" fill="url(#tl-bg)"/>
  <rect width="1200" height="296" rx="10" fill="url(#tl-nebula-l)"/>
  <rect width="1200" height="296" rx="10" fill="url(#tl-dots)"/>
  <rect width="1200" height="296" rx="10" fill="url(#tl-scan)"/>
  <line x1="165" y1="{line_y}" x2="1035" y2="{line_y}" stroke="{C['lavender']}" stroke-width="2.2" stroke-dasharray="6 5" opacity="0.72" class="flow"/>
  <!-- Glowing Energy Orb Travelling Across All 4 Chapters -->
  <circle cx="165" cy="{line_y}" r="4.5" fill="{C['white']}">
    <animate attributeName="cx" values="165;1035" dur="4.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" dur="4.2s" repeatCount="indefinite"/>
  </circle>
  <text x="36" y="34" fill="{C['muted']}" font-size="11.5" letter-spacing="1.8">▸ MEMORY LOG // CHAPTER CHECKPOINTS</text>
  {"".join(cards)}"""

    return svg_wrap(1200, 296, "Full-motion Journey timeline for Reza Widya Utama", defs, styles, body)


def build_timeline_mobile() -> str:
    defs = common_bg_defs("tlm")
    styles = """    .flow { animation: fl 6s linear infinite; }
    @keyframes fl { from { stroke-dashoffset: 0; } to { stroke-dashoffset: -100; } }"""

    cards = []
    lx = 46
    for idx, (date, title, l1, l2, col) in enumerate(JOURNEY):
        y = 58 + idx * 134
        cy = y + 56
        delay = f"{idx * 0.7:.1f}s"
        cards.append(f"""  <g>
    <circle cx="{lx}" cy="{cy}" r="11" fill="none" stroke="{col}" stroke-width="1.3">
      <animate attributeName="r" values="11;21" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.75;0" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>
    </circle>
    <circle cx="{lx}" cy="{cy}" r="11" fill="{C['void']}" stroke="{col}" stroke-width="2"/>
    {star4(lx, cy, 4.8, col, 1.0)}
    <line x1="{lx + 11}" y1="{cy}" x2="78" y2="{cy}" stroke="{col}" stroke-width="1.4" stroke-dasharray="3 3"/>
    {rpg_box(78, y, 378, 114, fill=C['void'], border=C['white'], outer_w=2.0, inset=4)}
    <text x="96" y="{y + 28}" fill="{col}" font-size="11.5" font-weight="700">[{esc(date)}]</text>
    <text x="96" y="{y + 52}" fill="{C['white']}" font-size="15.5" font-weight="800" class="sans">{esc(title)}</text>
    <text x="96" y="{y + 76}" fill="{C['muted']}" font-size="12">{esc(l1)}</text>
    <text x="96" y="{y + 95}" fill="{C['muted']}" font-size="12">{esc(l2)}</text>
  </g>""")

    body = f"""  <rect width="480" height="608" rx="10" fill="url(#tlm-bg)"/>
  <rect width="480" height="608" rx="10" fill="url(#tlm-dots)"/>
  <text x="26" y="34" fill="{C['muted']}" font-size="11" letter-spacing="1.6">▸ MEMORY LOG // CHECKPOINTS</text>
  <line x1="{lx}" y1="114" x2="{lx}" y2="516" stroke="{C['lavender']}" stroke-width="2" stroke-dasharray="5 5" opacity="0.7" class="flow"/>
  <circle cx="{lx}" cy="114" r="4" fill="{C['white']}">
    <animate attributeName="cy" values="114;516" dur="4.0s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" dur="4.0s" repeatCount="indefinite"/>
  </circle>
  {"".join(cards)}"""

    return svg_wrap(480, 608, "Mobile full-motion journey timeline", defs, styles, body)


# =====================================================================
# 8. TECH MARQUEE & FULL-MOTION 2x2 STACK INVENTORY
# =====================================================================
MARQUEE_ITEMS = [
    ("Rust", C["crimson"]),
    ("TypeScript", C["sky"]),
    ("Tauri v2", C["amber"]),
    ("Capacitor 8", C["mint"]),
    ("React 19", C["sky"]),
    ("Vite", C["lavender"]),
    ("Tailwind CSS", C["sky"]),
    ("WebAssembly", C["rose"]),
    ("Python", C["amber"]),
    ("After Effects", C["lavender"]),
    ("Premiere Pro", C["rose"]),
    ("Blender 3D", C["amber"]),
    ("Google Gemini", C["sky"]),
    ("Antigravity", C["lavender"]),
    ("OpenCode", C["mint"]),
    ("Hermes", C["rose"]),
]


def build_marquee(mobile: bool = False) -> str:
    w = 480 if mobile else 1200
    h = 68 if mobile else 76
    ph = 30 if mobile else 32
    py = (h - ph) / 2
    gap = 12.0

    cursor = 0.0
    one_track = []
    for label, col in MARQUEE_ITEMS:
        p_svg, pw = pill(cursor, py, label, col, height=ph, font_size=12.5)
        one_track.append(p_svg)
        cursor += pw + gap
    track_w = cursor

    track_html = "\n".join(one_track)
    dur = 26 if not mobile else 22

    defs = f"""    <linearGradient id="mq-fade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="black"/>
      <stop offset="8%" stop-color="white"/>
      <stop offset="92%" stop-color="white"/>
      <stop offset="100%" stop-color="black"/>
    </linearGradient>
    <mask id="mq-mask">
      <rect width="{w}" height="{h}" fill="url(#mq-fade)"/>
    </mask>"""

    styles = f"""    .track {{ animation: scroll {dur}s linear infinite; }}
    .bg-dots {{ animation: bgd 18s linear infinite; }}
    @keyframes scroll {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-{track_w:.1f}px); }} }}
    @keyframes bgd {{ 0% {{ transform: translateX(-160px); }} 100% {{ transform: translateX(0px); }} }}"""

    # Subtle counter-scrolling background star dots inside marquee
    dots_row = "".join(f'<circle cx="{dx}" cy="{12 if (dx // 40) % 2 == 0 else h - 12}" r="1.4" fill="{C["lavender"]}" opacity="0.45"/>' for dx in range(20, w + 200, 40))

    body = f"""  {rpg_box(2, 2, w - 4, h - 4, fill=C['void'], border=C['white'], outer_w=2.0, inset=4, radius=4)}
  <g mask="url(#mq-mask)">
    <g class="bg-dots">{dots_row}</g>
    <g class="track">
      <g>{track_html}</g>
      <g transform="translate({track_w:.1f}, 0)">{track_html}</g>
    </g>
  </g>"""

    return svg_wrap(w, h, "Full-motion tech stack and creative tools marquee", defs, styles, body)


STACK_CATEGORIES = [
    ("LANGUAGES & CORE", C["lavender"], ["Rust", "TypeScript", "JavaScript", "Python", "Java", "WebAssembly"]),
    ("CROSS-PLATFORM & UI", C["mint"], ["Tauri v2", "Capacitor 8", "React 19", "Vite", "Tailwind CSS", "PWA", "IndexedDB"]),
    ("CREATIVE MOTION & 3D", C["rose"], ["After Effects", "Premiere Pro", "Blender", "Motion SVG", "UI/UX Design"]),
    ("TOOLING & QA", C["sky"], ["Vitest", "Testing Library", "ESLint", "Prettier", "GitHub Actions", "Git"]),
]


def render_pill_flow(x0: float, y0: float, max_w: float, items: list[str], accent: str) -> str:
    out = []
    cx = x0
    cy = y0
    for idx, item in enumerate(items):
        est_w = max(68.0, len(item) * (12.5 * 0.63) + 34.0)
        if cx > x0 and (cx - x0 + est_w) > max_w:
            cx = x0
            cy += 38.0
        p_svg, pw = pill(cx, cy, item, accent, height=28, font_size=12.5, cls=f"fl-{(idx % 4) + 1}", pulse_dot=True)
        out.append(p_svg)
        cx += pw + 10.0
    return "\n".join(out)


def build_stack_desktop() -> str:
    defs = common_bg_defs("stk")
    styles = """    .fl-1 { animation: flt 3.2s ease-in-out infinite; }
    .fl-2 { animation: flt 3.2s ease-in-out infinite 0.45s; }
    .fl-3 { animation: flt 3.2s ease-in-out infinite 0.90s; }
    .fl-4 { animation: flt 3.2s ease-in-out infinite 1.35s; }
    .pdot { animation: pd 2.2s ease-in-out infinite; }
    .dash { animation: df 8s linear infinite; }
    @keyframes flt { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-3.5px); } }
    @keyframes pd { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
    @keyframes df { from { stroke-dashoffset: 0; } to { stroke-dashoffset: -70; } }"""

    positions = [(26, 24), (612, 24), (26, 204), (612, 204)]
    cw, ch = 562, 162

    cards = []
    for idx, ((title, col, items), (x, y)) in enumerate(zip(STACK_CATEGORIES, positions)):
        pills_svg = render_pill_flow(x + 22, y + 66, cw - 44, items, col)
        delay = f"{idx * 0.8:.1f}s"
        cards.append(f"""  <g>
    {rpg_box(x, y, cw, ch, fill=C['void'], border=C['white'], outer_w=2.2, inset=4.5)}
    <text x="{x + 22}" y="{y + 38}" fill="{col}" font-size="14" font-weight="800" letter-spacing="1.6">▸ {esc(title)}</text>
    <text x="{x + cw - 22}" y="{y + 38}" text-anchor="end" fill="{C['muted']}" font-size="11">{len(items)} ITEMS</text>
    <line x1="{x + 20}" y1="{y + 50}" x2="{x + cw - 20}" y2="{y + 50}" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4" class="dash"/>
    <circle cx="{x + 20}" cy="{y + 50}" r="2.6" fill="{col}">
      <animate attributeName="cx" values="{x + 20};{x + cw - 20}" dur="3.6s" begin="{delay}" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;0" dur="3.6s" begin="{delay}" repeatCount="indefinite"/>
    </circle>
    {pills_svg}
  </g>""")

    body = f"""  <rect width="1200" height="390" rx="10" fill="url(#stk-bg)"/>
  <rect width="1200" height="390" rx="10" fill="url(#stk-nebula-l)"/>
  <rect width="1200" height="390" rx="10" fill="url(#stk-nebula-r)"/>
  <rect width="1200" height="390" rx="10" fill="url(#stk-dots)"/>
  <rect width="1200" height="390" rx="10" fill="url(#stk-scan)"/>
  {"".join(cards)}"""

    return svg_wrap(1200, 390, "Full-motion tech stack and creative inventory", defs, styles, body)


def build_stack_mobile() -> str:
    defs = common_bg_defs("stkm")
    styles = """    .fl-1 { animation: flt 3.2s ease-in-out infinite; }
    .fl-2 { animation: flt 3.2s ease-in-out infinite 0.45s; }
    .fl-3 { animation: flt 3.2s ease-in-out infinite 0.90s; }
    .fl-4 { animation: flt 3.2s ease-in-out infinite 1.35s; }
    .pdot { animation: pd 2.2s ease-in-out infinite; }
    @keyframes flt { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-2.8px); } }
    @keyframes pd { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }"""

    cw = 432
    cards = []
    cy = 20
    for title, col, items in STACK_CATEGORIES:
        rx, rows = 0.0, 1
        for it in items:
            ew = max(68.0, len(it) * (12.5 * 0.63) + 34.0)
            if rx > 0 and rx + ew > cw - 40:
                rx = 0.0
                rows += 1
            rx += ew + 10.0
        ch = 74 + rows * 38
        pills_svg = render_pill_flow(44, cy + 62, cw - 40, items, col)
        cards.append(f"""  <g>
    {rpg_box(24, cy, cw, ch, fill=C['void'], border=C['white'], outer_w=2.1, inset=4.5)}
    <text x="44" y="{cy + 35}" fill="{col}" font-size="13.5" font-weight="800" letter-spacing="1.4">▸ {esc(title)}</text>
    <line x1="42" y1="{cy + 47}" x2="{24 + cw - 18}" y2="{cy + 47}" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="3 4"/>
    {pills_svg}
  </g>""")
        cy += ch + 16

    total_h = cy + 6
    body = f"""  <rect width="480" height="{total_h}" rx="10" fill="url(#stkm-bg)"/>
  <rect width="480" height="{total_h}" rx="10" fill="url(#stkm-dots)"/>
  {"".join(cards)}"""

    return svg_wrap(480, total_h, "Mobile full-motion tech stack inventory", defs, styles, body)


# =====================================================================
# 9. FULL-MOTION AI TOOLBOX ORBIT (3 Orbital Rings + Live Data Packet Pulses)
# =====================================================================
def orbit_emblem_svg(cx: float, cy: float, compact: bool = False) -> str:
    dx_side = 128 if compact else 148
    dy_vert = 108 if compact else 118
    r_outer = 108 if compact else 120
    r_mid = 76 if compact else 82
    r_inner = 56 if compact else 60

    nodes = [
        (0, -dy_vert, "Gemini", C["sky"]),
        (dx_side, 0, "Antigravity", C["lavender"]),
        (0, dy_vert, "OpenCode", C["mint"]),
        (-dx_side, 0, "Hermes", C["rose"]),
    ]

    rays = f"""    <g stroke="{C['dim']}" stroke-width="1" stroke-dasharray="2 5" opacity="0.45">
      <line x1="{cx - r_outer - 18}" y1="{cy}" x2="{cx + r_outer + 18}" y2="{cy}"/>
      <line x1="{cx}" y1="{cy - r_outer - 12}" x2="{cx}" y2="{cy + r_outer + 12}"/>
      <line x1="{cx - 88}" y1="{cy - 88}" x2="{cx + 88}" y2="{cy + 88}"/>
      <line x1="{cx + 88}" y1="{cy - 88}" x2="{cx - 88}" y2="{cy + 88}"/>
    </g>"""

    node_svgs = []
    for idx, (dx, dy, lbl, col) in enumerate(nodes):
        nx, ny = cx + dx, cy + dy
        bw = max(92.0, len(lbl) * 8.2 + 32.0)
        delay = f"{idx * 0.55:.2f}s"
        # Glowing data packet orb ping-ponging between AI CORE and each agent!
        node_svgs.append(
            f'  <g>\n'
            f'    <line x1="{cx}" y1="{cy}" x2="{nx}" y2="{ny}" stroke="{col}" stroke-width="1.3" stroke-dasharray="3 4" opacity="0.6"/>\n'
            f'    <circle r="3.4" fill="{col}">\n'
            f'      <animate attributeName="cx" values="{cx};{nx};{cx}" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>\n'
            f'      <animate attributeName="cy" values="{cy};{ny};{cy}" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>\n'
            f'      <animate attributeName="opacity" values="0.2;1;0.2" dur="2.6s" begin="{delay}" repeatCount="indefinite"/>\n'
            f'    </circle>\n'
            f'    <rect x="{nx - bw/2 - 2:.1f}" y="{ny - 18:.1f}" width="{bw + 4:.1f}" height="36" rx="3" fill="{col}" opacity="0.16"/>\n'
            f'    <rect x="{nx - bw/2:.1f}" y="{ny - 16:.1f}" width="{bw:.1f}" height="32" rx="2" fill="{C["void"]}" stroke="{C["white"]}" stroke-width="1.6"/>\n'
            f'    <rect x="{nx - bw/2 + 3:.1f}" y="{ny + 12.5:.1f}" width="{bw - 6:.1f}" height="2.2" fill="{col}"/>\n'
            f'    <circle cx="{nx - bw/2 + 12:.1f}" cy="{ny - 1:.1f}" r="3.6" fill="{col}">\n'
            f'      <animate attributeName="opacity" values="1;0.25;1" dur="1.8s" begin="{delay}" repeatCount="indefinite"/>\n'
            f'    </circle>\n'
            f'    <text x="{nx + 7:.1f}" y="{ny + 3.5:.1f}" text-anchor="middle" fill="{C["white"]}" font-size="12" font-weight="800">{esc(lbl)}</text>\n'
            f"  </g>"
        )

    return f"""  <g>
    <circle cx="{cx}" cy="{cy}" r="{r_outer + 22}" fill="{C['lavender']}" opacity="0.1">
      <animate attributeName="opacity" values="0.06;0.16;0.06" dur="3.6s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx}" cy="{cy}" r="{r_mid}" fill="{C['sky']}" opacity="0.09"/>
    {rays}

    <!-- Ring 1: Outer Clockwise Orbit -->
    <g class="spin-slow" style="transform-origin: {cx}px {cy}px;">
      <circle cx="{cx}" cy="{cy}" r="{r_outer}" fill="none" stroke="{C['lavender']}" stroke-width="1.4" stroke-dasharray="7 7" opacity="0.75"/>
      <circle cx="{cx + r_outer}" cy="{cy}" r="4.2" fill="{C['sky']}"/>
      <circle cx="{cx - r_outer}" cy="{cy}" r="4.2" fill="{C['rose']}"/>
      {star4(cx + r_outer * 0.707, cy - r_outer * 0.707, 5.4, C['amber'], 0.96)}
      {star4(cx - r_outer * 0.707, cy + r_outer * 0.707, 5.0, C['mint'], 0.94)}
    </g>

    <!-- Ring 2: Middle Counter-Clockwise Orbit -->
    <g class="spin-rev" style="transform-origin: {cx}px {cy}px;">
      <circle cx="{cx}" cy="{cy}" r="{r_mid}" fill="none" stroke="{C['sky']}" stroke-width="1.3" stroke-dasharray="4 6" opacity="0.7"/>
      {star4(cx, cy - r_mid, 6.0, C['white'], 0.95)}
      <circle cx="{cx}" cy="{cy + r_mid}" r="3.4" fill="{C['lavender']}"/>
    </g>

    <!-- Ring 3: Inner Fast Dotted Orbit -->
    <g class="spin-fast" style="transform-origin: {cx}px {cy}px;">
      <circle cx="{cx}" cy="{cy}" r="{r_inner}" fill="none" stroke="{C['mint']}" stroke-width="1.0" stroke-dasharray="2 6" opacity="0.65"/>
      <circle cx="{cx + r_inner}" cy="{cy}" r="2.6" fill="{C['amber']}"/>
    </g>

    <!-- Core Star Emblem -->
    <circle cx="{cx}" cy="{cy}" r="52" fill="{C['lavender']}" opacity="0.18">
      <animate attributeName="r" values="49;56;49" dur="2.8s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx}" cy="{cy}" r="47" fill="{C['void']}" stroke="{C['white']}" stroke-width="2.3"/>
    <circle cx="{cx}" cy="{cy}" r="41" fill="none" stroke="{C['sky']}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.85"/>
    {star4(cx, cy - 13, 14, C['sky'], 0.98, 'pulse')}
    <text x="{cx}" y="{cy + 14}" text-anchor="middle" fill="{C['white']}" font-size="11.5" font-weight="800" letter-spacing="1.6">AI CORE</text>
    <text x="{cx}" y="{cy + 28}" text-anchor="middle" fill="{C['lavender']}" font-size="9.2" font-weight="700" letter-spacing="0.8">4 AGENTS</text>

    {"".join(node_svgs)}
  </g>"""


def build_ai_desktop() -> str:
    defs = common_bg_defs("ai")
    styles = """    .spin-slow { animation: spin 26s linear infinite; }
    .spin-rev { animation: spinr 16s linear infinite; }
    .spin-fast { animation: spin 10s linear infinite; }
    .pulse { animation: pls 2.2s ease-in-out infinite; }
    .tw1 { animation: tws 2.8s ease-in-out infinite; }
    .sh0 { opacity: 0; animation: sh 4.4s ease-in-out infinite 0.0s both; }
    .sh1 { opacity: 0; animation: sh 4.4s ease-in-out infinite 1.1s both; }
    .sh2 { opacity: 0; animation: sh 4.4s ease-in-out infinite 2.2s both; }
    .sh3 { opacity: 0; animation: sh 4.4s ease-in-out infinite 3.3s both; }
    @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes spinr { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
    @keyframes pls { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.55; transform: scale(0.82); } }
    @keyframes tws { 0%, 100% { opacity: 0.98; transform: scale(1); } 50% { opacity: 0.25; transform: scale(0.7); } }
    @keyframes sh { 0% { transform: translateX(-160px); opacity: 0; } 18% { opacity: 0.9; } 82% { opacity: 0.9; } 100% { transform: translateX(620px); opacity: 0; } }"""

    skills = [
        ("✦ Google Gemini", "REASONING", "System design, deep research & multimodal problem solving", C["sky"]),
        ("✦ Antigravity", "AGENTIC IDE", "Multi-file refactors, visual checks & end-to-end builds", C["lavender"]),
        ("✦ OpenCode", "TERMINAL", "Fast CLI-native coding agent directly inside the shell", C["mint"]),
        ("✦ Hermes", "AUTOMATION", "Autonomous multi-agent workflows & task orchestration", C["rose"]),
    ]
    rows = []
    for i, (t, tag, desc, col) in enumerate(skills):
        ry = 114 + i * 66
        tag_w = len(tag) * 7.0 + 18
        rows.append(
            f'  <clipPath id="ai-rc-{i}"><rect x="594" y="{ry - 21}" width="554" height="54" rx="2"/></clipPath>\n'
            f'  <rect x="594" y="{ry - 21}" width="554" height="54" rx="2" fill="{C["deep"]}" stroke="{C["dim"]}" stroke-width="1.2"/>\n'
            f'  <g clip-path="url(#ai-rc-{i})"><rect x="594" y="{ry + 30.5}" width="150" height="2.5" fill="{col}" class="sh{i}"/></g>\n'
            f'  <rect x="594" y="{ry - 21}" width="4.5" height="54" fill="{col}">\n'
            f'    <animate attributeName="opacity" values="0.55;1;0.55" dur="2.4s" begin="{i * 0.5:.1f}s" repeatCount="indefinite"/>\n'
            f'  </rect>\n'
            f'  <text x="612" y="{ry}" fill="{col}" font-size="14.5" font-weight="800">{esc(t)}</text>\n'
            f'  <rect x="{1136 - tag_w:.1f}" y="{ry - 14}" width="{tag_w:.1f}" height="18" rx="2" fill="{C["void"]}" stroke="{col}" stroke-width="1" stroke-opacity="0.85"/>\n'
            f'  <text x="{1136 - tag_w/2:.1f}" y="{ry - 1.5}" text-anchor="middle" fill="{col}" font-size="9.5" font-weight="700" letter-spacing="0.8">{esc(tag)}</text>\n'
            f'  <text x="612" y="{ry + 22}" fill="{C["muted"]}" font-size="12.5">{esc(desc)}</text>'
        )

    body = f"""  <rect width="1200" height="380" rx="10" fill="url(#ai-bg)"/>
  <rect width="1200" height="380" rx="10" fill="url(#ai-nebula-l)"/>
  <rect width="1200" height="380" rx="10" fill="url(#ai-nebula-r)"/>
  <rect width="1200" height="380" rx="10" fill="url(#ai-dots)"/>
  <rect width="1200" height="380" rx="10" fill="url(#ai-scan)"/>

  {rpg_box(26, 24, 518, 332, fill=C['void'], border=C['white'], outer_w=2.3, inset=5, corners=True)}
  <text x="48" y="54" fill="{C['muted']}" font-size="10.5" letter-spacing="1.6">▸ CONSTELLATION // AGENT ORBIT</text>
  {star4(520, 50, 4.8, C['amber'], 0.92, 'tw1')}
  {star4(54, 330, 4.5, C['sky'], 0.9, 'tw1')}
  {orbit_emblem_svg(285, 198, compact=False)}

  {rpg_box(568, 24, 606, 332, fill=C['void'], border=C['white'], outer_w=2.3, inset=5, corners=True)}
  <text x="594" y="60" fill="{C['white']}" font-size="15" font-weight="800" letter-spacing="2">▸ EQUIPPED AI LOADOUT</text>
  <text x="1146" y="60" text-anchor="end" fill="{C['lavender']}" font-size="11.5">4 ACTIVE TOOLS</text>
  <line x1="594" y1="74" x2="1148" y2="74" stroke="{C['dim']}" stroke-width="1.1" stroke-dasharray="4 4"/>
  {"".join(rows)}"""

    return svg_wrap(1200, 380, "Full-motion AI Toolbox featuring Google Gemini, Antigravity, OpenCode, and Hermes", defs, styles, body)


def build_ai_mobile() -> str:
    defs = common_bg_defs("aim")
    styles = """    .spin-slow { animation: spin 26s linear infinite; }
    .spin-rev { animation: spinr 16s linear infinite; }
    .spin-fast { animation: spin 10s linear infinite; }
    .pulse { animation: pls 2.2s ease-in-out infinite; }
    @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes spinr { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
    @keyframes pls { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.55; transform: scale(0.82); } }"""

    skills = [
        ("✦ Google Gemini", "REASONING", "System design & multimodal analysis", C["sky"]),
        ("✦ Antigravity", "IDE AGENT", "Multi-file refactors & full builds", C["lavender"]),
        ("✦ OpenCode", "TERMINAL", "Fast CLI-native coding in the shell", C["mint"]),
        ("✦ Hermes", "AUTOMATION", "Autonomous workflows & orchestration", C["rose"]),
    ]
    rows = []
    for i, (t, tag, desc, col) in enumerate(skills):
        ry = 434 + i * 64
        tag_w = len(tag) * 6.8 + 14
        rows.append(
            f'  <rect x="44" y="{ry - 19}" width="392" height="52" rx="2" fill="{C["deep"]}" stroke="{C["dim"]}" stroke-width="1.1"/>\n'
            f'  <rect x="44" y="{ry - 19}" width="4" height="52" fill="{col}"/>\n'
            f'  <text x="60" y="{ry}" fill="{col}" font-size="13.5" font-weight="800">{esc(t)}</text>\n'
            f'  <rect x="{428 - tag_w:.1f}" y="{ry - 13}" width="{tag_w:.1f}" height="17" rx="2" fill="{C["void"]}" stroke="{col}" stroke-width="1" stroke-opacity="0.8"/>\n'
            f'  <text x="{428 - tag_w/2:.1f}" y="{ry - 1.5}" text-anchor="middle" fill="{col}" font-size="9" font-weight="700">{esc(tag)}</text>\n'
            f'  <text x="60" y="{ry + 21}" fill="{C["muted"]}" font-size="11.5">{esc(desc)}</text>'
        )

    body = f"""  <rect width="480" height="704" rx="10" fill="url(#aim-bg)"/>
  <rect width="480" height="704" rx="10" fill="url(#aim-dots)"/>

  {rpg_box(24, 22, 432, 316, fill=C['void'], border=C['white'], outer_w=2.2, inset=4.5, corners=True)}
  <text x="44" y="48" fill="{C['muted']}" font-size="10" letter-spacing="1.4">▸ AGENT ORBIT</text>
  {orbit_emblem_svg(240, 188, compact=True)}

  {rpg_box(24, 356, 432, 326, fill=C['void'], border=C['white'], outer_w=2.2, inset=4.5, corners=True)}
  <text x="44" y="388" fill="{C['white']}" font-size="14" font-weight="800" letter-spacing="1.6">▸ EQUIPPED AI LOADOUT</text>
  <line x1="44" y1="400" x2="436" y2="400" stroke="{C['dim']}" stroke-width="1" stroke-dasharray="4 4"/>
  {"".join(rows)}"""

    return svg_wrap(480, 704, "Mobile Full-Motion AI Toolbox", defs, styles, body)


# =====================================================================
# 10. FULL-MOTION SEMARANG NIGHT SKYLINE (Shooting Stars + Boulevard Traffic + Flame Glow)
# =====================================================================
def build_semarang_skyline() -> str:
    defs = common_bg_defs("smg")
    styles = """    .tw1 { animation: tws 2.4s ease-in-out infinite; }
    .tw2 { animation: tws 3.6s ease-in-out infinite 1.1s; }
    .hw1 { animation: hw 5.5s linear infinite; }
    .hw2 { animation: hw2 7.5s linear infinite; }
    .hw3 { animation: hw 9.5s linear infinite; }
    .glow { animation: gl 2.0s ease-in-out infinite; }
    .glow-soft { animation: gls 2.4s ease-in-out infinite; }
    .sht1 { opacity: 0; animation: s1 6.0s linear infinite both; }
    .sht2 { opacity: 0; animation: s2 8.2s linear infinite 2.8s both; }
    .car1 { animation: c1 5.4s linear infinite; }
    .car2 { animation: c2 6.8s linear infinite 1.5s both; }
    .car3 { animation: c1 4.2s linear infinite 2.8s both; }
    @keyframes tws { 0%, 100% { opacity: 0.96; } 50% { opacity: 0.18; } }
    @keyframes hw { from { transform: translateX(0px); } to { transform: translateX(-240px); } }
    @keyframes hw2 { from { transform: translateX(-240px); } to { transform: translateX(0px); } }
    @keyframes gl { 0%, 100% { opacity: 1; } 50% { opacity: 0.55; } }
    @keyframes gls { 0%, 100% { opacity: 0.18; } 50% { opacity: 0.06; } }
    @keyframes s1 { 0%, 66% { transform: translate(0px, 0px); opacity: 0; } 72% { opacity: 0.95; } 88% { transform: translate(-180px, 60px); opacity: 0; } 100% { opacity: 0; } }
    @keyframes s2 { 0%, 70% { transform: translate(0px, 0px); opacity: 0; } 76% { opacity: 0.88; } 92% { transform: translate(-160px, 52px); opacity: 0; } 100% { opacity: 0; } }
    @keyframes c1 { 0% { transform: translateX(-80px); } 100% { transform: translateX(1280px); } }
    @keyframes c2 { 0% { transform: translateX(1280px); } 100% { transform: translateX(-80px); } }"""

    def wave(y0: float, amp: float, phase: float) -> str:
        pts = []
        for x in range(0, 1681, 20):
            y = y0 + math.sin((x / 240.0) * 2 * math.pi + phase) * amp
            pts.append(f"{'M' if x == 0 else 'L'} {x} {y:.1f}")
        return " ".join(pts)

    lit_windows = [
        (78, 108, C["amber"]), (92, 108, C["sky"]), (78, 122, C["lavender"]),
        (160, 96, C["amber"]), (174, 112, C["amber"]), (188, 96, C["sky"]),
        (794, 104, C["lavender"]), (810, 120, C["amber"]), (832, 104, C["sky"]),
        (984, 100, C["sky"]), (1000, 116, C["amber"]), (1062, 106, C["lavender"]),
        (1076, 106, C["amber"]), (1126, 114, C["sky"]),
    ]
    win_svg = "\n  ".join(
        f'<rect x="{wx}" y="{wy}" width="6" height="8" rx="1" fill="{wc}" class="{"tw1" if i % 2 == 0 else "tw2"}"/>'
        for i, (wx, wy, wc) in enumerate(lit_windows)
    )
    arches = "\n  ".join(
        f'<path d="M {ax} 138 L {ax} 118 A 7 7 0 0 1 {ax + 14} 118 L {ax + 14} 138 Z" fill="{C["amber"]}" opacity="0.6" class="{"tw1" if i % 2 == 0 else "tw2"}"/>'
        for i, ax in enumerate(range(288, 456, 26))
    )

    body = f"""  <clipPath id="smg-c"><rect width="1200" height="164" rx="10"/></clipPath>
  <g clip-path="url(#smg-c)">
    <rect width="1200" height="164" fill="url(#smg-bg)"/>
    <rect width="1200" height="164" fill="url(#smg-nebula-l)"/>
    <rect width="1200" height="164" fill="url(#smg-nebula-r)"/>
    <rect width="1200" height="164" fill="url(#smg-dots)"/>

    <!-- 2 Shooting Stars -->
    <line x1="480" y1="16" x2="546" y2="-6" stroke="{C['sky']}" stroke-width="1.6" stroke-linecap="round" class="sht1"/>
    <line x1="1080" y1="18" x2="1140" y2="-2" stroke="{C['lavender']}" stroke-width="1.4" stroke-linecap="round" class="sht2"/>

    <!-- 3 Layered Flowing Harmonic Guitar Waves -->
    <path d="{wave(58, 7.5, 0.0)}" fill="none" stroke="{C['lavender']}" stroke-width="1.3" opacity="0.4" class="hw1"/>
    <path d="{wave(66, 5.5, 1.8)}" fill="none" stroke="{C['sky']}" stroke-width="1.1" opacity="0.34" class="hw2"/>
    <path d="{wave(74, 4.0, 3.2)}" fill="none" stroke="{C['rose']}" stroke-width="0.95" opacity="0.28" class="hw3"/>

    {star4(110, 34, 5.0, C['white'], 0.94, 'tw1')}
    {star4(236, 44, 4.0, C['lavender'], 0.88, 'tw2')}
    {star4(520, 30, 4.8, C['sky'], 0.92, 'tw2')}
    {star4(714, 38, 5.2, C['white'], 0.94, 'tw1')}
    {star4(876, 32, 4.4, C['rose'], 0.88, 'tw2')}
    {star4(1096, 46, 5.4, C['lavender'], 0.92, 'tw1')}
    <circle cx="950" cy="36" r="22" fill="{C['amber']}" class="glow-soft"/>
    <path d="M 946 24 A 15 15 0 1 0 956 48 A 11.5 11.5 0 1 1 946 24 Z" fill="{C['amber']}" opacity="0.92"/>

    <!-- City Skyline Silhouettes -->
    <g fill="#080710" stroke="{C['dim']}" stroke-width="1.1">
      <rect x="30" y="96" width="84" height="68"/>
      <rect x="136" y="80" width="76" height="84"/>
      <rect x="224" y="106" width="44" height="58"/>
      <rect x="276" y="98" width="194" height="66"/>
      <rect x="276" y="76" width="24" height="22"/>
      <path d="M 276 76 Q 288 60 300 76 Z"/>
      <rect x="446" y="76" width="24" height="22"/>
      <path d="M 446 76 Q 458 60 470 76 Z"/>
      <rect x="570" y="138" width="60" height="26"/>
      <polygon points="586,138 594,58 606,58 614,138"/>
      <rect x="692" y="106" width="64" height="58"/>
      <rect x="772" y="88" width="88" height="76"/>
      <rect x="876" y="102" width="62" height="62"/>
      <rect x="962" y="82" width="74" height="82"/>
      <rect x="1048" y="92" width="64" height="72"/>
      <rect x="1120" y="104" width="54" height="60"/>
    </g>

    <!-- Glowing Tugu Muda Flame Tip with Expanding Ripple -->
    <circle cx="600" cy="48" r="14" fill="none" stroke="{C['amber']}" stroke-width="1.1">
      <animate attributeName="r" values="8;26" dur="2.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <circle cx="600" cy="48" r="16" fill="{C['amber']}" class="glow-soft"/>
    <path d="M 600 34 C 606 44 607 52 600 58 C 593 52 594 44 600 34 Z" fill="{C['amber']}" class="glow"/>

    {arches}
    {win_svg}

    <!-- Boulevard Road + Gliding Night Traffic Light Streaks -->
    <line x1="16" y1="154" x2="1184" y2="154" stroke="{C['lavender']}" stroke-width="1" opacity="0.5"/>
    <rect x="0" y="151" width="38" height="2.4" rx="1.2" fill="{C['sky']}" opacity="0.9" class="car1"/>
    <rect x="0" y="156" width="32" height="2.2" rx="1.1" fill="{C['rose']}" opacity="0.85" class="car2"/>
    <rect x="0" y="151" width="24" height="2.0" rx="1.0" fill="{C['amber']}" opacity="0.85" class="car3"/>

    <text x="26" y="26" fill="{C['muted']}" font-size="10.5" letter-spacing="1.8">▸ SEMARANG AT NIGHT // TUGU MUDA &amp; LAWANG SEWU</text>
  </g>"""

    return svg_wrap(1200, 164, "Full-motion Semarang at night skyline with Tugu Muda, Lawang Sewu, and night lights", defs, styles, body)


# =====================================================================
# 11. FULL-MOTION SAVE POINT FOOTER (Desktop 1200x176 & Mobile 480x216)
# =====================================================================
def build_footer(mobile: bool = False) -> str:
    w = 480 if mobile else 1200
    h = 216 if mobile else 176
    uid = "ftm" if mobile else "ft"
    defs = common_bg_defs(uid)
    styles = """    .tri { animation: trib 1.0s ease-in-out infinite; }
    .tw1 { animation: tws 2.6s ease-in-out infinite; }
    .tw2 { animation: tws 3.4s ease-in-out infinite 1.0s; }
    .swp { animation: swp 4.6s ease-in-out infinite; }
    .hw { animation: hw 7s linear infinite; }
    @keyframes trib { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(3.5px); } }
    @keyframes tws { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.22; transform: scale(0.7); } }
    @keyframes swp { 0% { transform: translateX(-220px); opacity: 0; } 20% { opacity: 0.9; } 80% { opacity: 0.9; } 100% { transform: translateX(920px); opacity: 0; } }
    @keyframes hw { from { transform: translateX(0px); } to { transform: translateX(-240px); } }"""

    wpts = " ".join(
        f"{'M' if x == 0 else 'L'} {x} {96 + math.sin((x / 240.0) * 2 * math.pi) * 9:.1f}"
        for x in range(0, 1681, 20)
    )

    if not mobile:
        body = f"""  <clipPath id="ft-c"><rect width="1200" height="176" rx="10"/></clipPath>
  <g clip-path="url(#ft-c)">
    <rect width="1200" height="176" fill="url(#ft-bg)"/>
    <rect width="1200" height="176" fill="url(#ft-nebula-l)"/>
    <rect width="1200" height="176" fill="url(#ft-nebula-r)"/>
    <rect width="1200" height="176" fill="url(#ft-dots)"/>
    <path d="{wpts}" fill="none" stroke="{C['lavender']}" stroke-width="1.2" opacity="0.32" class="hw"/>
    {star4(74, 48, 6.2, C['white'], 0.94, 'tw1')}
    {star4(1124, 52, 6.8, C['lavender'], 0.94, 'tw2')}
    {star4(104, 134, 4.8, C['sky'], 0.88, 'tw2')}
    {star4(1092, 136, 5.0, C['rose'], 0.88, 'tw1')}

    {rpg_box(160, 42, 880, 110, fill=C['void'], border=C['white'], outer_w=2.4, inset=5, corners=True)}
    <clipPath id="ft-bc"><rect x="160" y="42" width="880" height="110"/></clipPath>
    <g clip-path="url(#ft-bc)">
      <rect x="160" y="42" width="220" height="3" fill="url(#ft-shimmer)" class="swp"/>
    </g>
    {rpg_box(184, 18, 168, 34, fill=C['void'], border=C['white'], outer_w=2.0, inset=3.5)}
    <text x="268" y="39.5" text-anchor="middle" fill="{C['sky']}" font-size="12.5" font-weight="800" letter-spacing="2">SAVE POINT</text>

    <text x="600" y="92" text-anchor="middle" fill="{C['white']}" font-size="17" font-weight="700" class="sans">"Thanks for visiting. Stay curious, keep building."</text>
    <text x="600" y="124" text-anchor="middle" fill="{C['muted']}" font-size="13">Made with ☕ &amp; six strings in Semarang, Indonesia · Reza Widya Utama (@WidyatamaX)</text>
    <polygon points="1008,122 1020,122 1014,132" fill="{C['white']}" class="tri"/>
  </g>"""
    else:
        body = f"""  <clipPath id="ftm-c"><rect width="480" height="216" rx="10"/></clipPath>
  <g clip-path="url(#ftm-c)">
    <rect width="480" height="216" fill="url(#ftm-bg)"/>
    <rect width="480" height="216" fill="url(#ftm-nebula-l)"/>
    <rect width="480" height="216" fill="url(#ftm-dots)"/>
    <path d="{wpts}" fill="none" stroke="{C['lavender']}" stroke-width="1.1" opacity="0.28" class="hw"/>
    {star4(42, 26, 4.8, C['white'], 0.94, 'tw1')}
    {star4(438, 28, 5.2, C['lavender'], 0.94, 'tw2')}

    {rpg_box(22, 46, 436, 148, fill=C['void'], border=C['white'], outer_w=2.2, inset=4.5, corners=True)}
    {rpg_box(40, 22, 152, 32, fill=C['void'], border=C['white'], outer_w=2.0, inset=3.5)}
    <text x="116" y="42.5" text-anchor="middle" fill="{C['sky']}" font-size="12" font-weight="800" letter-spacing="1.8">SAVE POINT</text>

    <text x="240" y="96" text-anchor="middle" fill="{C['white']}" font-size="15" font-weight="700" class="sans">"Thanks for visiting.</text>
    <text x="240" y="118" text-anchor="middle" fill="{C['white']}" font-size="15" font-weight="700" class="sans">Stay curious, keep building."</text>
    <text x="240" y="152" text-anchor="middle" fill="{C['muted']}" font-size="11.5">Made with ☕ &amp; six strings in Semarang</text>
    <text x="240" y="170" text-anchor="middle" fill="{C['lavender']}" font-size="11.5">@WidyatamaX</text>
    <polygon points="426,168 438,168 432,178" fill="{C['white']}" class="tri"/>
  </g>"""

    return svg_wrap(w, h, "Full-Motion Save Point Footer - WidyatamaX", defs, styles, body)


def write_and_validate(rel_path: str, content: str) -> None:
    ET.fromstring(content.encode("utf-8"))
    if "\u2014" in content or "\u2013" in content:
        raise ValueError(f"Em/en dash found in {rel_path}")
    if "@keyframes" not in content and "<animate" not in content:
        raise ValueError(f"Static SVG without animation: {rel_path}")
    out = ASSETS / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main() -> None:
    undip_uri = load_undip_data_uri()

    files: dict[str, str] = {
        "header.svg": build_header_desktop(),
        "m/header.svg": build_header_mobile(),
        "desk.svg": build_desk(undip_uri),
        "neofetch.svg": build_neofetch_desktop(),
        "m/neofetch.svg": build_neofetch_mobile(),
        "projects/openformu.svg": build_project_openformu(),
        "projects/signal-01.svg": build_project_signal01(),
        "projects/signal-02.svg": build_project_signal02(),
        "timeline.svg": build_timeline_desktop(),
        "m/timeline.svg": build_timeline_mobile(),
        "marquee.svg": build_marquee(mobile=False),
        "m/marquee.svg": build_marquee(mobile=True),
        "stack.svg": build_stack_desktop(),
        "m/stack.svg": build_stack_mobile(),
        "ai-orbit.svg": build_ai_desktop(),
        "m/ai-orbit.svg": build_ai_mobile(),
        "divider.svg": build_divider(mobile=False),
        "m/divider.svg": build_divider(mobile=True),
        "semarang.svg": build_semarang_skyline(),
        "footer.svg": build_footer(mobile=False),
        "m/footer.svg": build_footer(mobile=True),
    }

    sections = [
        ("about", "ABOUT ME", "CH.01", C["lavender"]),
        ("projects", "PROJECTS & LAB", "CH.02", C["mint"]),
        ("journey", "JOURNEY", "CH.03", C["sky"]),
        ("stack", "TECH STACK", "CH.04", C["amber"]),
        ("ai", "AI TOOLBOX", "CH.05", C["rose"]),
        ("stats", "GITHUB STATS", "CH.06", C["lavender"]),
    ]
    for slug, title, ch, col in sections:
        files[f"sections/{slug}.svg"] = build_section_header(title, ch, col, mobile=False)
        files[f"m/section-{slug}.svg"] = build_section_header(title, ch, col, mobile=True)

    icon_mail = (
        f'<rect x="0" y="3" width="18" height="13" rx="1.5" fill="none" stroke="{C["white"]}" stroke-width="1.6"/>'
        f'<path d="M 1 4 L 9 11 L 17 4" fill="none" stroke="{C["rose"]}" stroke-width="1.6" stroke-linejoin="round"/>'
    )
    icon_gh = (
        f'<circle cx="9" cy="10" r="7.5" fill="none" stroke="{C["white"]}" stroke-width="1.6"/>'
        f'<path d="M 5.5 11.5 L 7.5 9.5 L 5.5 7.5 M 9.5 12.5 L 13 12.5" fill="none" stroke="{C["lavender"]}" stroke-width="1.6" stroke-linecap="round"/>'
    )

    files["social/email.svg"] = build_social_btn(296, "rezawidyautama567@gmail.com", C["rose"], icon_mail)
    files["social/github.svg"] = build_social_btn(184, "@WidyatamaX", C["lavender"], icon_gh)

    for rel, content in files.items():
        write_and_validate(rel, content)

    print(f"Generated and XML-validated {len(files)} full-motion Nightscape RPG SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
