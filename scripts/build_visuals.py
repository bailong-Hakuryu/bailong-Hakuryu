#!/usr/bin/env python3
"""Build refined 'Nacho Sky Atelier' visual assets inspired by amashiro.com/profile/.

Craft elevations:
- Unified paper-cut sky-cyan offset shadow across all cards, SNS squares, and speech balloons.
- Balanced masthead with offset-shadow chunky '白龙', floating sunlit bubbles, and bobbing 3-eyed cat.
- Labeled amashiro-style cyan SNS squares (clear without hover on mobile).
- Two-tone (deep ink + sky cyan / soft blush) circular LIKES medallions and Nachoneko-directed speech balloon.
- Deliberate two-tier 2x2 Works hierarchy: 140px flagship cards (E.R.I.I, UpdateLock) + 118px sleek companion
  cards (DeepSeek Harness, Kipfel Wardrobe) — flush 728px desktop grid & 95-100% 1:1 mobile stacking.
"""

from __future__ import annotations

import base64
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, features

ASSETS_DIR = Path("assets")
FONT_CACHE_PATH = Path(__file__).resolve().parent / "font_subsets.json"
FONT_CACHE: dict[str, dict[str, str]] = (
    json.loads(FONT_CACHE_PATH.read_text(encoding="utf-8"))
    if FONT_CACHE_PATH.exists()
    else {}
)


def font_face_css(*keys: str) -> str:
    """Emit inline base64 WOFF2 @font-face rules for zero-network GitHub SVG rendering."""
    rules = []
    for k in keys:
        entry = FONT_CACHE.get(k)
        if not entry:
            continue
        rules.append(
            f'    @font-face {{ font-family: "{entry["css_name"]}"; font-style: normal; '
            f'font-weight: {entry["weight"]}; '
            f'src: url("data:font/woff2;base64,{entry["woff2_b64"]}") format("woff2"); }}'
        )
    return "\n".join(rules)

WHISPERS = [
    "Building memory for agents",
    "Quiet tools for Windows",
    "Coding until Nachoneko says I'm doing well.",
    "代码、记忆，还有一点猫",
    "Powered by code, curiosity, and cat energy.",
    "Context first · Evidence driven · Reversible",
    "sudo make me a better developer",
    "Writing code while waiting for headpats.",
    "Compiling experience into lasting memory...",
    "Probably polishing a tool at 3 AM.",
    "It works on my machine. Probably.",
    "One more clean commit won't hurt.",
]

THEMES = {
    "light": {
        "card_bg": "#FFFFFF",
        "card_shadow": "#DFF2FB",
        "cloud_wash": "#ECF8FE",
        "cloud_beam": "#E2F4FC",
        "border": "#CFE9F6",
        "divider": "#E5F3FA",
        "ink": "#203142",
        "ink_shadow": "#CBEBF9",
        "body": "#3B5368",
        "muted": "#6E879C",
        "cyan": "#1DB7E8",
        "cyan_deep": "#1293C0",
        "cyan_soft": "#E6F6FD",
        "cyan_shadow": "#BFE8F8",
        "blush": "#F4A9C0",
        "medallion_bg": "#FFFFFF",
        "medallion_ring": "#D0E8F5",
        "bubble_bg": "#F6FCFF",
        "bubble_border": "#C7E6F5",
        "cat_body": "#1E2630",
        "cat_rim": "#364454",
        "whisper": "#467087",
    },
    "dark": {
        "card_bg": "#0F1824",
        "card_shadow": "#07101A",
        "cloud_wash": "#14273A",
        "cloud_beam": "#172E44",
        "border": "#20384F",
        "divider": "#1B2F43",
        "ink": "#F0F8FC",
        "ink_shadow": "#103D54",
        "body": "#BED0DF",
        "muted": "#7D98AF",
        "cyan": "#38C6F0",
        "cyan_deep": "#6AD7F6",
        "cyan_soft": "#162E43",
        "cyan_shadow": "#0E394E",
        "blush": "#F4AFC4",
        "medallion_bg": "#122131",
        "medallion_ring": "#25405B",
        "bubble_bg": "#132233",
        "bubble_border": "#25415C",
        "cat_body": "#1B2533",
        "cat_rim": "#466380",
        "whisper": "#8BCADF",
    },
}

SPARKLE = "M0,-5.5 C0.6,-1.8 1.8,-0.6 5.5,0 C1.8,0.6 0.6,1.8 0,5.5 C-0.6,1.8 -1.8,0.6 -5.5,0 C-1.8,-0.6 -0.6,-1.8 0,-5.5 Z"


def write_svg(path: Path, content: str) -> None:
    ET.fromstring(content)
    path.write_text(content, encoding="utf-8")
    print(f"SVG OK: {path} ({len(content)} bytes)")


def build_framed_banner() -> None:
    src = ASSETS_DIR / "banner.jpg"
    if not src.exists():
        raise FileNotFoundError(src)
    if not features.check("webp"):
        raise RuntimeError("Pillow WebP encoder unavailable")

    img = Image.open(src).convert("RGBA")
    w, h = img.size
    scale = 4
    sw, sh = w * scale, h * scale
    radius = 24 * scale

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    # Dual-layer glass plate rim: subtle sky-cyan outer + whisper white inner highlight
    rim = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rim)
    rdraw.rounded_rectangle(
        (2, 2, sw - 3, sh - 3),
        radius=radius - 2,
        outline=(120, 218, 248, 165),
        width=6,
    )
    rdraw.rounded_rectangle(
        (8, 8, sw - 9, sh - 9),
        radius=radius - 8,
        outline=(255, 255, 255, 85),
        width=3,
    )
    rim = rim.resize((w, h), Image.Resampling.LANCZOS)
    out = Image.alpha_composite(out, rim)

    dst = ASSETS_DIR / "banner-framed.webp"
    out.save(dst, format="WEBP", quality=89, method=6)
    print(f"WEBP OK: {dst} ({w}x{h}, {dst.stat().st_size} bytes)")


def load_sticker_data_uri() -> str:
    raw = (ASSETS_DIR / "nachoneko-sticker.png").read_bytes()
    return f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"


def three_eyed_cat_svg(x: float, y: float, scale: float, t: dict, animate: bool = True) -> str:
    """Original plump 3-eyed black spirit-cat with glowing pastel ring eyes and fuwafuwa float."""
    anim = (
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 -4;0 0" dur="2.9s" calcMode="spline" '
        'keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>'
        if animate
        else ""
    )
    return f'''  <g transform="translate({x}, {y}) scale({scale})">
    <g>
      {anim}
      <path d="M-19,-4 L-15,-20 L-5,-12 Q0,-14 5,-12 L15,-20 L19,-4 C23,8 17,18 0,18 C-17,18 -23,8 -19,-4 Z"
            fill="{t["cat_body"]}" stroke="{t["cat_rim"]}" stroke-width="1.2"/>
      <ellipse cx="-10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_body"]}"/>
      <ellipse cx="10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_body"]}"/>
      <circle cx="-10.5" cy="2.5" r="4.1" fill="none" stroke="#5CE1FF" stroke-width="2.1"/>
      <circle cx="0" cy="1.8" r="4.3" fill="none" stroke="#A6F5D2" stroke-width="2.1"/>
      <circle cx="10.5" cy="2.5" r="4.1" fill="none" stroke="#F8B4D9" stroke-width="2.1"/>
    </g>
  </g>'''


def build_masthead_svg(theme_key: str) -> str:
    """Balanced amashiro-style masthead: Quicksand eyebrow, ZCOOL KuaiLe '白龙', 3-eyed cat, ZCOOL XiaoWei tagline."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(280, 48, 0.72, t, animate=True)
    ff = font_face_css("masthead_en", "masthead_cn_display", "masthead_cn_tag")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="114" viewBox="0 0 360 114" role="img" aria-label="白龙 Bailong Hakuryu — 让 Agent 记得走过的路，也让工具安静地解决问题。">
  <style>
{ff}
    .eyebrow {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 3px;
      fill: {t["cyan"]};
    }}
    .name-shadow {{
      font-family: "AtKuaiLe", "ZCOOL KuaiLe", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 42px;
      font-weight: 400;
      letter-spacing: 8px;
      fill: {t["ink_shadow"]};
      text-anchor: middle;
    }}
    .name {{
      font-family: "AtKuaiLe", "ZCOOL KuaiLe", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 42px;
      font-weight: 400;
      letter-spacing: 8px;
      fill: {t["ink"]};
      text-anchor: middle;
    }}
    .tagline {{
      font-family: "AtXiaoWei", "ZCOOL XiaoWei", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 13.0px;
      font-weight: 400;
      letter-spacing: 0.35px;
      fill: {t["body"]};
      text-anchor: middle;
    }}
    .tag-en {{
      font-family: "AtQuick", "Quicksand", sans-serif;
      font-size: 12.6px;
      font-weight: 700;
      fill: {t["cyan_deep"]};
    }}
  </style>

  <!-- Wide-tracked rounded sky-cyan subtitle -->
  <text x="167" y="18" class="eyebrow" text-anchor="end">Bailong</text>
  <g transform="translate(180, 14)" fill="{t["cyan"]}">
    <path d="{SPARKLE}">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="3.2s" repeatCount="indefinite"/>
    </path>
  </g>
  <text x="193" y="18" class="eyebrow" text-anchor="start">Hakuryu</text>

  <!-- Left balancing sunlit sky-bubbles & sparkle -->
  <circle cx="80" cy="52" r="5.5" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="1" opacity="0.85"/>
  <circle cx="67" cy="40" r="2.8" fill="{t["blush"]}" opacity="0.72"/>
  <g transform="translate(95, 36) scale(0.75)" fill="{t["cyan"]}" opacity="0.82">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.8s" repeatCount="indefinite"/></path>
  </g>

  <!-- Hand-crafted rounded display name with subtle tactile cyan offset shadow -->
  <text x="186" y="70.5" class="name-shadow">白龙</text>
  <text x="184" y="68" class="name">白龙</text>

  <!-- Right floating cute 3-eyed black cat -->
{cat}

  <!-- Editorial poetic tagline folded cleanly into hero -->
  <text x="180" y="102" class="tagline">让 <tspan class="tag-en">Agent</tspan> 记得走过的路，也让工具安静地解决问题。</text>
</svg>
'''


def build_whisper_svg(theme_key: str) -> str:
    """True character-by-character stepped SMIL typewriter + fast backspace + blinking sky-cyan cursor.

    Uses embedded JetBrains Mono (English) and ZCOOL XiaoWei (CJK) with per-cell <tspan x="..."> centering,
    ensuring zero glyph clipping and consistent custom typography across Windows, macOS, iOS, and Android.
    """
    t = THEMES[theme_key]
    ff = font_face_css("whisper_mono", "whisper_cn")
    font_size = 13.0
    slot = 4.4
    total = slot * len(WHISPERS)
    center_x = 210.0

    def char_width(ch: str) -> float:
        if ord(ch) > 0x2E80:
            return 14.4
        return 7.9

    def kt(sec: float) -> str:
        return f"{min(1.0, max(0.0, sec / total)):.6f}"

    masks_xml = []
    groups_xml = []

    for idx, text in enumerate(WHISPERS):
        is_cn = any(ord(ch) > 0x2E80 for ch in text)
        line_cls = "line-cn" if is_cn else "line"

        # Cumulative cell boundaries after each character
        cum = [0.0]
        for ch in text:
            cum.append(round(cum[-1] + char_width(ch), 2))
        total_w = cum[-1]
        start_x = round(center_x - total_w / 2.0, 2)
        n = len(text)

        # Render each non-space glyph centered in its exact cell [cum[i], cum[i+1]]
        tspans = []
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            cx = round(start_x + (cum[i] + cum[i + 1]) / 2.0, 2)
            tspans.append(f'<tspan x="{cx:.2f}">{escape(ch)}</tspan>')
        tspans_str = "".join(tspans)

        s0 = idx * slot
        type_dur = 1.90
        hold_end = s0 + 3.50
        erase_end = s0 + 4.18
        slot_end = s0 + 4.30

        # Build strictly monotonically increasing discrete keyTimes (< 1.0 per SMIL discrete spec)
        times: list[float] = []
        w_vals: list[float] = []
        c_vals: list[str] = []

        if idx == 0:
            # Start immediately at t=0 with char 1 visible so first paint is never empty
            times.append(0.0)
            w_vals.append(round(cum[1] + 1.0, 2))
            c_vals.append(f"{round(cum[1] + 2.0, 2)} 0")
            first_step = 2
        else:
            times.append(0.0)
            w_vals.append(0.0)
            c_vals.append("0 0")
            times.append(s0)
            w_vals.append(0.0)
            c_vals.append("0 0")
            first_step = 1

        # Type forward character-by-character
        for step in range(first_step, n + 1):
            ts = s0 + (type_dur * step / n)
            w = cum[step]
            times.append(ts)
            w_vals.append(round(w + 1.0, 2))
            c_vals.append(f"{round(w + 2.0, 2)} 0")

        # Backspace swiftly (~2 chars per step) after hold
        erase_steps = list(range(n - 2, -1, -2))
        if not erase_steps or erase_steps[-1] != 0:
            erase_steps.append(0)
        for j, ch_idx in enumerate(erase_steps, start=1):
            ts = hold_end + ((erase_end - hold_end) * j / len(erase_steps))
            w = cum[ch_idx]
            times.append(ts)
            w_vals.append(round(w + (1.0 if ch_idx > 0 else 0.0), 2))
            c_vals.append(f"{round(w + (2.0 if ch_idx > 0 else 0.0), 2)} 0")

        kt_str = ";".join(kt(sec) for sec in times)
        w_str = ";".join(f"{v:.2f}" for v in w_vals)
        c_str = ";".join(c_vals)

        init_w = w_vals[0]
        masks_xml.append(
            f'    <mask id="tm{idx}">\n'
            f'      <rect x="{start_x - 1.0:.2f}" y="0" width="{init_w:.2f}" height="28" fill="#FFFFFF">\n'
            f'        <animate attributeName="width" dur="{total:.1f}s" calcMode="discrete" repeatCount="indefinite"\n'
            f'                 values="{w_str}" keyTimes="{kt_str}"/>\n'
            f'      </rect>\n'
            f'    </mask>'
        )

        if idx == 0:
            vis_vals = "1;0"
            vis_times = f"0;{kt(slot_end)}"
            init_op = "1"
        else:
            vis_vals = "0;1;0"
            vis_times = f"0;{kt(s0)};{kt(slot_end)}"
            init_op = "0"

        groups_xml.append(
            f'  <g class="t-grp t-grp-{idx}" opacity="{init_op}">\n'
            f'    <animate attributeName="opacity" dur="{total:.1f}s" calcMode="discrete" repeatCount="indefinite"\n'
            f'             values="{vis_vals}" keyTimes="{vis_times}"/>\n'
            f'    <text y="19" class="{line_cls}" mask="url(#tm{idx})">{tspans_str}</text>\n'
            f'    <rect class="cursor" x="{start_x:.2f}" y="6.5" width="2" height="15.5" rx="1">\n'
            f'      <animateTransform attributeName="transform" type="translate" dur="{total:.1f}s" calcMode="discrete" repeatCount="indefinite"\n'
            f'                        values="{c_str}" keyTimes="{kt_str}"/>\n'
            f'      <animate attributeName="opacity" values="1;0;1" dur="0.78s" calcMode="discrete" repeatCount="indefinite"/>\n'
            f'    </rect>\n'
            f'  </g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="28" viewBox="0 0 420 28" role="img" aria-label="白龙的动态打字介绍">
  <defs>
{chr(10).join(masks_xml)}
  </defs>
  <style>
{ff}
    .line {{
      font-family: "AtMono", "JetBrains Mono", "Cascadia Code", "SFMono-Regular", Consolas, monospace;
      font-size: {font_size:.1f}px;
      font-weight: 500;
      fill: {t["whisper"]};
      text-anchor: middle;
    }}
    .line-cn {{
      font-family: "AtXiaoWei", "ZCOOL XiaoWei", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 13.8px;
      font-weight: 400;
      fill: {t["whisper"]};
      text-anchor: middle;
    }}
    .cursor {{ fill: {t["cyan"]}; }}
    @media (prefers-reduced-motion: reduce) {{
      .t-grp {{ display: none; }}
      .t-grp-0 {{ display: inline; opacity: 1 !important; }}
      .t-grp-0 .line {{ mask: none !important; }}
      .cursor {{ display: none; }}
    }}
  </style>
{chr(10).join(groups_xml)}
</svg>
'''


def build_sns_btn_svg(theme_key: str, short_label: str, aria_label: str, icon_svg: str) -> str:
    """amashiro.com offset-shadow sky-cyan rounded square + crisp Quicksand micro-label (56x60)."""
    t = THEMES[theme_key]
    ff = font_face_css("sns_en")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="56" height="60" viewBox="0 0 56 60" role="img" aria-label="{escape(aria_label)}">
  <style>
{ff}
    .lbl {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 10.6px;
      font-weight: 700;
      letter-spacing: 0.3px;
      fill: {t["muted"]};
      text-anchor: middle;
    }}
  </style>
  <rect x="12" y="7" width="36" height="36" rx="10" fill="{t["cyan_shadow"]}"/>
  <rect x="9" y="3" width="36" height="36" rx="10" fill="{t["cyan"]}"/>
  <g transform="translate(18, 12)" fill="#FFFFFF" stroke="#FFFFFF">{icon_svg}</g>
  <text x="28" y="55" class="lbl">{escape(short_label)}</text>
</svg>
'''


def build_section_rule_svg(theme_key: str, en_label: str, cn_label: str) -> str:
    """Centered 340px amashiro-style cyan winged sparkle title — Quicksand + ZCOOL XiaoWei."""
    t = THEMES[theme_key]
    ff = font_face_css("sec_en", "sec_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="36" viewBox="0 0 340 36" role="img" aria-label="{escape(en_label)} {escape(cn_label)}">
  <defs>
    <linearGradient id="wl" x1="12" y1="0" x2="108" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="wr" x1="232" y1="0" x2="328" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .en {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 2.6px;
      fill: {t["cyan"]};
      text-anchor: middle;
    }}
    .cn {{
      font-family: "AtXiaoWei", "ZCOOL XiaoWei", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 12px;
      font-weight: 400;
      letter-spacing: 1.5px;
      fill: {t["muted"]};
      text-anchor: middle;
    }}
  </style>
  <line x1="12" y1="12" x2="100" y2="12" stroke="url(#wl)" stroke-width="1.2" stroke-linecap="round"/>
  <g transform="translate(108, 12) scale(0.75)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <text x="170" y="16" class="en">{escape(en_label)}</text>
  <g transform="translate(232, 12) scale(0.75)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <line x1="240" y1="12" x2="328" y2="12" stroke="url(#wr)" stroke-width="1.2" stroke-linecap="round"/>
  <text x="170" y="32" class="cn">{escape(cn_label)}</text>
</svg>
'''


def build_profile_dossier_svg(theme_key: str) -> str:
    """Left 360x240 amashiro STATUS + two-tone LIKES circular medallion card with Quicksand & LXGW Marker Gothic."""
    t = THEMES[theme_key]
    ff = font_face_css("dossier_en", "dossier_cn")
    medallions = [
        (
            70,
            "Memory",
            f'<circle cx="0" cy="-6.5" r="2.6" stroke="{t["cyan"]}"/><circle cx="-7.5" cy="5" r="2.3"/><circle cx="7.5" cy="5" r="2.3"/>'
            '<path d="M-1.5,-4.2 L-6,3 M1.5,-4.2 L6,3 M-5,5 L5,5"/>'
            f'<path d="M9,-9 C9.4,-7.5 10,-6.9 11.5,-6.5 C10,-6.1 9.4,-5.5 9,-4 C8.6,-5.5 8,-6.1 6.5,-6.5 C8,-6.9 8.6,-7.5 9,-9 Z" fill="{t["cyan"]}" stroke="none"/>',
        ),
        (
            180,
            "Win32 Tools",
            '<path d="M0,-10 L8,-6.8 V0.5 C8,5.5 4.6,9.2 0,10.8 C-4.6,9.2 -8,5.5 -8,0.5 V-6.8 Z"/>'
            f'<rect x="-3.2" y="-0.6" width="6.4" height="5.2" rx="1.2" stroke="{t["cyan"]}"/>'
            f'<path d="M-1.8,-0.6 V-2.6 A1.8,1.8 0 0 1 1.8,-2.6 V-0.6" stroke="{t["cyan"]}"/>',
        ),
        (
            290,
            "Nachoneko",
            '<path d="M-9,5 L-7,-6.5 L-2,-2.2 Q0,-3 2,-2.2 L7,-6.5 L9,5 C9,9.5 5,11 0,11 C-5,11 -9,9.5 -9,5 Z"/>'
            '<path d="M-4.2,3.2 Q-3,2 -1.8,3.2 M1.8,3.2 Q3,2 4.2,3.2"/>'
            '<path d="M-1.8,6.2 Q0,7.8 1.8,6.2"/>'
            f'<circle cx="-5.5" cy="5.8" r="1.4" fill="{t["blush"]}" stroke="none" opacity="0.85"/>'
            f'<circle cx="5.5" cy="5.8" r="1.4" fill="{t["blush"]}" stroke="none" opacity="0.85"/>'
            f'<circle cx="5.4" cy="-3.2" r="1.3" fill="{t["cyan"]}" stroke="none"/>',
        ),
    ]
    med_xml = []
    for cx, label, icon in medallions:
        med_xml.append(
            f'  <circle cx="{cx + 1.5}" cy="177.5" r="25" fill="{t["card_shadow"]}"/>\n'
            f'  <circle cx="{cx}" cy="175" r="25" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.3"/>\n'
            f'  <g transform="translate({cx}, 175)" fill="none" stroke="{t["ink"]}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">{icon}</g>\n'
            f'  <text x="{cx}" y="216" class="med-lbl" text-anchor="middle">{escape(label)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="240" viewBox="0 0 360 240" role="img" aria-label="白龙 STATUS 与 LIKES">
  <defs>
    <clipPath id="pd-clip"><rect x="1" y="1" width="353" height="232" rx="16"/></clipPath>
  </defs>
  <style>
{ff}
    text {{ font-family: "AtQuick", "AtMarker", -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif; }}
    .sec {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 2px; fill: {t["cyan"]}; }}
    .key {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.6px; font-weight: 700; letter-spacing: 0.9px; fill: {t["cyan"]}; }}
    .val {{ font-family: "AtQuick", "AtMarker", sans-serif; font-size: 11.8px; font-weight: 700; fill: {t["ink"]}; }}
    .val-cn {{ font-family: "AtMarker", "LXGW Marker Gothic", sans-serif; font-size: 12px; font-weight: 400; fill: {t["ink"]}; }}
    .med-lbl {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11.2px; font-weight: 700; fill: {t["body"]}; }}
  </style>

  <!-- Tactile paper-cut sky offset shadow -->
  <rect x="5" y="6" width="353" height="232" rx="16" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="353" height="232" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <path d="M1,1 L162,1 Q128,44 72,52 Q28,58 1,90 Z" fill="{t["cloud_wash"]}" clip-path="url(#pd-clip)"/>

  <!-- STATUS section -->
  <text x="26" y="29" class="sec">STATUS</text>
  <line x1="20" y1="36" x2="336" y2="36" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.75"/>
  <g transform="translate(20, 36)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

  <text x="26" y="58" class="key">ROLE</text>
  <text x="90" y="58" class="val">Agent &amp; Windows <tspan class="val-cn">开发者</tspan></text>
  <text x="26" y="79" class="key">FOCUS</text>
  <text x="90" y="79" class="val">Agent Memory · RAG · Eval</text>
  <text x="26" y="100" class="key">STACK</text>
  <text x="90" y="100" class="val">Python · TS · C++ · PowerShell</text>

  <!-- LIKES section -->
  <text x="26" y="129" class="sec">LIKES</text>
  <line x1="20" y1="136" x2="336" y2="136" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.75"/>
  <g transform="translate(20, 136)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

{chr(10).join(med_xml)}
</svg>
'''


def build_profile_nacho_svg(theme_key: str, sticker_uri: str) -> str:
    """Right 360x240 companion card with ZCOOL XiaoWei speech note, JetBrains Mono motto, and Caveat autograph."""
    t = THEMES[theme_key]
    ff = font_face_css("nacho_en", "nacho_cn", "nacho_mono", "nacho_sign")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="240" viewBox="0 0 360 240" role="img" aria-label="关于白龙与 Nachoneko">
  <defs>
    <clipPath id="pn-clip"><rect x="1" y="1" width="353" height="232" rx="16"/></clipPath>
    <radialGradient id="nacho-sun" cx="76%" cy="46%" r="50%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
{ff}
    .tag {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.5px; font-weight: 700; letter-spacing: 2.2px; fill: {t["cyan"]}; }}
    .quote-b {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 14px; font-weight: 400; letter-spacing: 0.4px; fill: {t["ink"]}; stroke: {t["ink"]}; stroke-width: 0.35; paint-order: stroke; }}
    .quote {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 12.6px; font-weight: 400; letter-spacing: 0.2px; fill: {t["body"]}; }}
    .motto {{ font-family: "AtMono", "JetBrains Mono", monospace; font-size: 7.9px; font-weight: 500; fill: {t["muted"]}; }}
    .autograph {{ font-family: "AtCaveat", "Caveat", cursive; font-size: 12.6px; font-weight: 600; fill: {t["muted"]}; }}
  </style>

  <!-- Tactile paper-cut sky offset shadow -->
  <rect x="5" y="6" width="353" height="232" rx="16" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="353" height="232" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Sunlit diagonal sky beam matching banner.jpg -->
  <path d="M180,1 L354,1 L354,233 L112,233 Z" fill="{t["cloud_wash"]}" opacity="0.72" clip-path="url(#pn-clip)"/>
  <path d="M242,1 L296,1 L190,233 L142,233 Z" fill="{t["cloud_beam"]}" opacity="0.5" clip-path="url(#pn-clip)"/>
  <rect x="1" y="1" width="353" height="232" rx="16" fill="url(#nacho-sun)" clip-path="url(#pn-clip)"/>

  <!-- Subtle pawprint & sunlit dots -->
  <g transform="translate(322, 34) rotate(14) scale(0.76)" fill="{t["cyan"]}" opacity="0.18">
    <ellipse cx="0" cy="6" rx="8" ry="6"/>
    <circle cx="-9" cy="-2" r="3.4"/>
    <circle cx="-3" cy="-6.8" r="3.5"/>
    <circle cx="3.6" cy="-6.5" r="3.5"/>
    <circle cx="9.2" cy="-1.8" r="3.3"/>
  </g>
  <circle cx="222" cy="186" r="3.2" fill="{t["blush"]}" opacity="0.45"/>
  <g transform="translate(218, 28) scale(0.75)" fill="{t["cyan"]}" opacity="0.75">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.6s" repeatCount="indefinite"/></path>
  </g>

  <!-- Speech bubble with tail pointing cleanly right toward Nachoneko -->
  <path d="M30,24 H192 Q204,24 204,36 V96 L214,104 L204,112 V160 Q204,172 192,172 H30 Q18,172 18,160 V36 Q18,24 30,24 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.2"/>
  <text x="32" y="45" class="tag">ABOUT ME</text>
  <text x="32" y="70" class="quote-b">你好，我是白龙</text>
  <text x="32" y="93" class="quote">比起堆叠功能，更在意系统</text>
  <text x="32" y="112" class="quote">能否真正复用过去的经验，</text>
  <text x="32" y="131" class="quote">也偏爱原生、克制、随时可</text>
  <text x="32" y="150" class="quote">回退的工具与清亮猫系世界。</text>

  <!-- Smiling Nachoneko sticker with gentle fuwafuwa float -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="3.4s"
                      calcMode="spline" keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>
    <image href="{sticker_uri}" x="216" y="40" width="128" height="156" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Bottom engineering motto & handwritten artist signature -->
  <text x="18" y="214" class="motto">Context first · Evidence driven · Reversible</text>
  <text x="331" y="215" class="autograph" text-anchor="end">Insp. Nachoneko</text>
  <path d="M338.5,210.5 C338.5,209.1 336.7,208.6 336.1,209.8 C335.5,208.6 333.7,209.1 333.7,210.5 C333.7,212.1 336.1,213.7 336.1,213.7 C336.1,213.7 338.5,212.1 338.5,210.5 Z"
        fill="{t["blush"]}" opacity="0.9"/>
</svg>
'''


def build_flagship_work_svg(theme_key: str, cfg: dict) -> str:
    """Tier-1 Flagship work card (360x142): Outfit title, Quicksand pill, LXGW Marker Gothic body, JetBrains Mono meta."""
    t = THEMES[theme_key]
    ff = font_face_css("works_title", "works_pill", "works_mono", f"work_{cfg['slug']}_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="142" viewBox="0 0 360 142" role="img" aria-labelledby="wt wd">
  <title id="wt">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="wd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
    <clipPath id="wk-clip"><rect x="1" y="1" width="353" height="134" rx="16"/></clipPath>
  </defs>
  <style>
{ff}
    .w-title {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 16.5px; font-weight: 700; letter-spacing: -0.2px; fill: {t["ink"]}; }}
    .w-sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.8px; font-weight: 400; fill: {t["muted"]}; }}
    .w-body {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 12px; font-weight: 400; fill: {t["body"]}; }}
    .w-pill {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.4px; font-weight: 700; fill: {t["cyan_deep"]}; }}
    .w-meta {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 10px; font-weight: 500; fill: {t["muted"]}; }}
  </style>

  <rect x="5" y="6" width="353" height="134" rx="16" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="353" height="134" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <path d="M242,1 L354,1 L354,74 Q298,62 266,32 Q250,16 242,1 Z" fill="{t["cloud_wash"]}" clip-path="url(#wk-clip)"/>

  <!-- Circular two-tone line-art medallion -->
  <circle cx="38" cy="36" r="19" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.25"/>
  <g transform="translate(38, 36)" fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"].format(cyan=t["cyan"], blush=t["blush"])}
  </g>

  <text x="68" y="33" class="w-title">{escape(cfg["title"])}</text>
  <text x="68" y="49" class="w-sub">{escape(cfg["subtitle"])}</text>

  <!-- Soft sky-cyan language tag -->
  <rect x="{cfg["pill_x"]}" y="20" width="{cfg["pill_w"]}" height="20" rx="10" fill="{t["cyan_soft"]}"/>
  <text x="{cfg["pill_x"] + cfg["pill_w"] / 2:.1f}" y="33.5" class="w-pill" text-anchor="middle">{escape(cfg["lang"])}</text>

  <text x="22" y="79" class="w-body">{escape(cfg["line1"])}</text>
  <text x="22" y="98" class="w-body">{escape(cfg["line2"])}</text>

  <line x1="22" y1="109" x2="334" y2="109" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="22" y="124.5" class="w-meta">{escape(cfg["meta"])}</text>
  <g transform="translate(330, 121) scale(0.68)" fill="{t["cyan"]}" opacity="0.85">
    <path d="{SPARKLE}"/>
  </g>
</svg>
'''


def build_companion_work_svg(theme_key: str, cfg: dict) -> str:
    """Tier-2 Sleek companion work card (360x120): Outfit title, Quicksand pill, LXGW Marker Gothic body."""
    t = THEMES[theme_key]
    ff = font_face_css("works_title", "works_pill", f"work_{cfg['slug']}_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="120" viewBox="0 0 360 120" role="img" aria-labelledby="ct cd">
  <title id="ct">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="cd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <style>
{ff}
    .w-title {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 15.5px; font-weight: 700; letter-spacing: -0.2px; fill: {t["ink"]}; }}
    .w-sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.6px; font-weight: 400; fill: {t["muted"]}; }}
    .w-body {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 11.8px; font-weight: 400; fill: {t["body"]}; }}
    .w-lang {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.2px; font-weight: 700; fill: {t["cyan_deep"]}; }}
  </style>

  <rect x="4" y="5" width="354" height="113" rx="14" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="354" height="113" rx="14" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.15"/>

  <circle cx="34" cy="31" r="15.5" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.2"/>
  <g transform="translate(34, 31) scale(0.86)" fill="none" stroke="{t["ink"]}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"].format(cyan=t["cyan"], blush=t["blush"])}
  </g>

  <text x="59" y="29" class="w-title">{escape(cfg["title"])}</text>
  <text x="59" y="44" class="w-sub">{escape(cfg["subtitle"])}</text>

  <rect x="{cfg["pill_x"]}" y="18" width="{cfg["pill_w"]}" height="19" rx="9.5" fill="{t["cyan_soft"]}"/>
  <text x="{cfg["pill_x"] + cfg["pill_w"] / 2:.1f}" y="30.8" class="w-lang" text-anchor="middle">{escape(cfg["lang"])}</text>

  <text x="20" y="72" class="w-body">{escape(cfg["line1"])}</text>
  <text x="20" y="92" class="w-body">{escape(cfg["line2"])}</text>
</svg>
'''


def build_signoff_svg(theme_key: str) -> str:
    """amashiro.com Hennyano-style balloon with ZCOOL XiaoWei whisper & ZCOOL KuaiLe farewell + bobbing 3-eyed cat."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(288, 49, 0.92, t, animate=True)
    ff = font_face_css("signoff_sub", "signoff_main")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="90" viewBox="0 0 340 90" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <style>
{ff}
    .b-sub {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 11.6px; font-weight: 400; letter-spacing: 0.4px; fill: {t["muted"]}; text-anchor: middle; }}
    .b-main {{ font-family: "AtKuaiLe", "ZCOOL KuaiLe", sans-serif; font-size: 16.8px; font-weight: 400; letter-spacing: 1px; fill: {t["ink"]}; text-anchor: middle; }}
  </style>

  <!-- Soft offset shadow behind speech balloon -->
  <path d="M25,18 H231 Q243,18 243,30 V44 L253,50 L243,56 V66 Q243,78 231,78 H25 Q13,78 13,66 V30 Q13,18 25,18 Z"
        fill="{t["card_shadow"]}"/>
  <path d="M22,14 H228 Q240,14 240,26 V40 L250,46 L240,52 V62 Q240,74 228,74 H22 Q10,74 10,62 V26 Q10,14 22,14 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.2"/>
  <text x="120" y="37" class="b-sub">谢谢你路过这间小小的代码房间</text>
  <path d="M214.2,32.5 C214.2,31.1 212.4,30.6 211.8,31.8 C211.2,30.6 209.4,31.1 209.4,32.5 C209.4,34.1 211.8,35.7 211.8,35.7 C211.8,35.7 214.2,34.1 214.2,32.5 Z"
        fill="{t["blush"]}" opacity="0.9"/>
  <text x="125" y="60" class="b-main">またね，下一段记忆见</text>

  <!-- Twinkling sparkle beside the floating cat -->
  <g transform="translate(316, 20) scale(0.68)" fill="{t["cyan"]}">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.4s" repeatCount="indefinite"/></path>
  </g>
{cat}
</svg>
'''


ICON_BLOG = (
    '<circle cx="9" cy="9" r="7" fill="none" stroke-width="1.6"/>'
    '<ellipse cx="9" cy="9" rx="3.4" ry="7" fill="none" stroke-width="1.4"/>'
    '<line x1="2.2" y1="9" x2="15.8" y2="9" stroke-width="1.4"/>'
)

ICON_X = (
    '<path d="M10.6,7.6 L16.2,1.5 H14.6 L9.9,6.8 L6.1,1.5 H1.6 L7.5,9.8 L1.6,16.5 H3.2 L8.3,10.8 L12.4,16.5 H16.9 Z" stroke="none"/>'
)

ICON_MAIL = (
    '<rect x="1.8" y="3.5" width="14.4" height="11" rx="2.2" fill="none" stroke-width="1.6"/>'
    '<path d="M2.6,4.8 L9,9.8 L15.4,4.8" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
)

FLAGSHIP_WORKS = [
    {
        "slug": "erii",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎 · Agent Memory",
        "lang": "Python",
        "pill_x": 280,
        "pill_w": 54,
        "line1": "双轨长期记忆引擎，覆盖经验回想与印象整合，",
        "line2": "让 LLM Agent 在后续任务中直接复用过去经验。",
        "meta": "Agent Memory · RAG · Zero-Dependency",
        "icon": (
            '<circle cx="0" cy="-6" r="2.3" stroke="{cyan}"/><circle cx="-6.8" cy="4.8" r="2.1"/><circle cx="6.8" cy="4.8" r="2.1"/>'
            '<path d="M-1.4,-3.8 L-5.4,2.8 M1.4,-3.8 L5.4,2.8 M-4.5,4.8 L4.5,4.8"/>'
        ),
    },
    {
        "slug": "updatelock",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫 · Native ACL",
        "lang": "C++",
        "pill_x": 290,
        "pill_w": 44,
        "line1": "基于原生 Win32 API 与 NTFS ACL 的更新守卫，",
        "line2": "安静暂停或恢复微信等软件自动更新，清晰可逆。",
        "meta": "Win32 API · NTFS ACL · PowerShell",
        "icon": (
            '<path d="M0,-9 L7.2,-6 V0.6 C7.2,5 4.2,8.4 0,9.8 C-4.2,8.4 -7.2,5 -7.2,0.6 V-6 Z"/>'
            '<path d="M-2.6,0.8 L-0.6,2.8 L3.2,-1.4" stroke="{cyan}"/>'
        ),
    },
]

COMPANION_WORKS = [
    {
        "slug": "dsh",
        "title": "DeepSeek Harness",
        "subtitle": "工程编排 & 安全门禁双插件",
        "lang": "TypeScript",
        "pill_x": 268,
        "pill_w": 68,
        "line1": "面向 AI 研发流程的控制面双插件：支持 /mission",
        "line2": "任务编排发布门禁，以及 /security 策略评估裁决。",
        "icon": (
            '<rect x="-8" y="-6.5" width="6" height="5" rx="1.4"/>'
            '<rect x="2" y="1.5" width="6" height="5" rx="1.4" stroke="{cyan}"/>'
            '<circle cx="5" cy="-4" r="2.2" stroke="{cyan}"/>'
            '<path d="M-2,-4 H2.6 M-5,-1.5 V4 H2"/>'
        ),
    },
    {
        "slug": "kipfel",
        "title": "Kipfel Wardrobe",
        "subtitle": "L4D2 创意工坊装扮管理工具",
        "lang": "Python",
        "pill_x": 282,
        "pill_w": 54,
        "line1": "L4D2 Kipfel 模组桌面端装扮管理工具，支持",
        "line2": "实时 3D 预览、配饰开关、染色、夜光与一键恢复。",
        "icon": (
            '<path d="M0,-8.5 L7.2,-4.2 V4.2 L0,8.5 L-7.2,4.2 V-4.2 Z"/>'
            '<path d="M0,-8.5 V0 M0,0 L7.2,-4.2 M0,0 L-7.2,-4.2 M0,0 V8.5" stroke="{cyan}"/>'
            '<circle cx="0" cy="0" r="2" fill="{blush}" stroke="none"/>'
        ),
    },
]


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_framed_banner()
    sticker_uri = load_sticker_data_uri()

    for theme in ("light", "dark"):
        write_svg(ASSETS_DIR / f"masthead-{theme}.svg", build_masthead_svg(theme))
        write_svg(ASSETS_DIR / f"whisper-{theme}.svg", build_whisper_svg(theme))
        write_svg(ASSETS_DIR / f"sns-blog-{theme}.svg", build_sns_btn_svg(theme, "Blog", "Blog · 白龙.cn", ICON_BLOG))
        write_svg(ASSETS_DIR / f"sns-x-{theme}.svg", build_sns_btn_svg(theme, "X", "X · @Hakuryubailong", ICON_X))
        write_svg(ASSETS_DIR / f"sns-mail-{theme}.svg", build_sns_btn_svg(theme, "Mail", "Mail · bailong996633@gmail.com", ICON_MAIL))
        write_svg(ASSETS_DIR / f"profile-dossier-{theme}.svg", build_profile_dossier_svg(theme))
        write_svg(ASSETS_DIR / f"profile-nacho-{theme}.svg", build_profile_nacho_svg(theme, sticker_uri))
        write_svg(ASSETS_DIR / f"sec-works-{theme}.svg", build_section_rule_svg(theme, "WORKS", "正在做的事"))
        write_svg(ASSETS_DIR / f"sec-footprint-{theme}.svg", build_section_rule_svg(theme, "FOOTPRINT", "足迹与统计"))
        for work in FLAGSHIP_WORKS:
            write_svg(ASSETS_DIR / f"work-{work['slug']}-{theme}.svg", build_flagship_work_svg(theme, work))
        for work in COMPANION_WORKS:
            write_svg(ASSETS_DIR / f"work-{work['slug']}-{theme}.svg", build_companion_work_svg(theme, work))
        write_svg(ASSETS_DIR / f"signoff-{theme}.svg", build_signoff_svg(theme))


if __name__ == "__main__":
    main()
