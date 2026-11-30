#!/usr/bin/env python3
"""Build 'Nacho Sky Atelier — Gallery Edition' visual assets inspired by amashiro.com/profile/.

Design principles:
- Break box fatigue: frameless amashiro-style open editorial Profile spread (STATUS/LIKES + Nachoneko)
  contrasted against tactile paper-cut Works showcase cards.
- Signature Nacho details: subtle cat-ear 'PROFILE' watermark crest in masthead, frosted sky-glass
  typewriter ribbon, crystal-sheen acrylic SNS keycaps, and harmonious 4-accent palette pulled directly
  from the 3-eyed cat's pastel ring eyes (Cyan, Mint, Periwinkle, Blush).
- Bespoke offline subsetted WOFF2 typography embedded per SVG (zero external font requests).
- Desktop side-by-side (<=360px pairs) & Mobile 375px 1:1 legibility in both Light and Dark GitHub modes.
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
        "card_shadow": "#DDF0FA",
        "glass_bg": "#F5FBFF",
        "glass_border": "#CFE9F7",
        "canvas_wash": "#EAF7FE",
        "cloud_wash": "#ECF8FE",
        "cloud_beam": "#E1F3FC",
        "wm": "#D8EFFB",
        "border": "#CFE9F6",
        "divider": "#E5F3FA",
        "ink": "#203142",
        "ink_shadow": "#C7E9F9",
        "body": "#3B5368",
        "muted": "#6E879C",
        "cyan": "#1DB7E8",
        "cyan_deep": "#108FBC",
        "cyan_soft": "#E6F7FE",
        "cyan_shadow": "#BBE6F7",
        "mint": "#1BB8A5",
        "mint_deep": "#0E8A7B",
        "mint_soft": "#E4FAF6",
        "peri": "#5588EE",
        "peri_deep": "#3866C9",
        "peri_soft": "#EAF1FF",
        "blush": "#E67EA5",
        "blush_deep": "#C25580",
        "blush_soft": "#FDF0F5",
        "medallion_bg": "#FFFFFF",
        "medallion_ring": "#CFE8F5",
        "bubble_bg": "#FFFFFF",
        "bubble_border": "#C7E6F5",
        "cat_body": "#1E2630",
        "cat_rim": "#364454",
        "whisper": "#3C647B",
    },
    "dark": {
        "card_bg": "#0F1824",
        "card_shadow": "#060E17",
        "glass_bg": "#101E2E",
        "glass_border": "#1F3850",
        "canvas_wash": "#102133",
        "cloud_wash": "#14273A",
        "cloud_beam": "#172E44",
        "wm": "#15283C",
        "border": "#20384F",
        "divider": "#1B2F43",
        "ink": "#F0F8FC",
        "ink_shadow": "#104059",
        "body": "#BED0DF",
        "muted": "#7D98AF",
        "cyan": "#38C6F0",
        "cyan_deep": "#75DDF9",
        "cyan_soft": "#132D42",
        "cyan_shadow": "#0D384D",
        "mint": "#3CDCC6",
        "mint_deep": "#78EBDB",
        "mint_soft": "#102D2E",
        "peri": "#7BA8FF",
        "peri_deep": "#A7C5FF",
        "peri_soft": "#162643",
        "blush": "#F49EC0",
        "blush_deep": "#FAC1D7",
        "blush_soft": "#2E1C2C",
        "medallion_bg": "#122131",
        "medallion_ring": "#25405B",
        "bubble_bg": "#122131",
        "bubble_border": "#26435F",
        "cat_body": "#1B2533",
        "cat_rim": "#496885",
        "whisper": "#94D1E6",
    },
}

SPARKLE = "M0,-5.5 C0.6,-1.8 1.8,-0.6 5.5,0 C1.8,0.6 0.6,1.8 0,5.5 C-0.6,1.8 -1.8,0.6 -5.5,0 C-1.8,-0.6 -0.6,-1.8 0,-5.5 Z"
HEART = "M2.4,-1.0 C2.4,-2.4 0.6,-2.9 0,-1.7 C-0.6,-2.9 -2.4,-2.4 -2.4,-1.0 C-2.4,0.6 0,2.2 0,2.2 C0,2.2 2.4,0.6 2.4,-1.0 Z"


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
    radius = 26 * scale

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    # Crystal acrylic gallery rim: sky-cyan outer hairline + inner luminous daylight bevel
    rim = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rim)
    rdraw.rounded_rectangle(
        (2, 2, sw - 3, sh - 3),
        radius=radius - 2,
        outline=(118, 218, 248, 175),
        width=6,
    )
    rdraw.rounded_rectangle(
        (9, 9, sw - 10, sh - 10),
        radius=radius - 9,
        outline=(255, 255, 255, 105),
        width=3,
    )
    rim = rim.resize((w, h), Image.Resampling.LANCZOS)
    out = Image.alpha_composite(out, rim)

    dst = ASSETS_DIR / "banner-framed.webp"
    out.save(dst, format="WEBP", quality=90, method=6)
    print(f"WEBP OK: {dst} ({w}x{h}, {dst.stat().st_size} bytes)")


def load_sticker_data_uri() -> str:
    raw = (ASSETS_DIR / "nachoneko-sticker.png").read_bytes()
    return f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"


def three_eyed_cat_svg(x: float, y: float, scale: float, t: dict, animate: bool = True) -> str:
    """Original plump 3-eyed black spirit-cat with glowing cyan/mint/pink ring eyes and fuwafuwa float."""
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
    """Gallery Edition amashiro-inspired masthead: cat-ear PROFILE crest, plump ZCOOL KuaiLe '白龙', 3-eyed cat, ZCOOL XiaoWei tagline."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(282, 72, 0.76, t, animate=True)
    ff = font_face_css("masthead_wm", "masthead_en", "masthead_cn_display", "masthead_cn_tag")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="136" viewBox="0 0 360 136" role="img" aria-label="白龙 Bailong Hakuryu — 让 Agent 记得走过的路，也让工具安静地解决问题。">
  <defs>
    <clipPath id="wm-clip"><rect x="70" y="0" width="220" height="23"/></clipPath>
  </defs>
  <style>
{ff}
    .wm {{
      font-family: "AtWm", "Outfit", sans-serif;
      font-size: 27px;
      font-weight: 800;
      letter-spacing: 7px;
      fill: {t["wm"]};
      text-anchor: middle;
    }}
    .eyebrow {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 3.1px;
      fill: {t["cyan"]};
    }}
    .name-shadow {{
      font-family: "AtKuaiLe", "ZCOOL KuaiLe", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 44px;
      font-weight: 400;
      letter-spacing: 9px;
      fill: {t["ink_shadow"]};
      stroke: {t["ink_shadow"]};
      stroke-width: 1.6;
      stroke-linejoin: round;
      paint-order: stroke;
      text-anchor: middle;
    }}
    .name {{
      font-family: "AtKuaiLe", "ZCOOL KuaiLe", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 44px;
      font-weight: 400;
      letter-spacing: 9px;
      fill: {t["ink"]};
      stroke: {t["ink"]};
      stroke-width: 1.6;
      stroke-linejoin: round;
      paint-order: stroke;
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

  <!-- Signature amashiro-inspired half-peeking cat-ear 'PROFILE' watermark crest -->
  <g clip-path="url(#wm-clip)" opacity="0.92">
    <text x="184" y="26" class="wm">PROFILE</text>
    <!-- Cute tiny cat ears perched centered above the 'O' -->
    <path d="M152.3,8.5 L155.0,2.5 L159.0,6.8 Z" fill="{t["wm"]}"/>
    <path d="M169.0,8.5 L166.3,2.5 L162.3,6.8 Z" fill="{t["wm"]}"/>
  </g>
  <path d="M108,24 Q180,18 252,24" fill="none" stroke="{t["divider"]}" stroke-width="1" stroke-linecap="round"/>

  <!-- Wide-tracked rounded sky-cyan subtitle -->
  <text x="167" y="42" class="eyebrow" text-anchor="end">Bailong</text>
  <g transform="translate(180, 38)" fill="{t["cyan"]}">
    <path d="{SPARKLE}">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="3.2s" repeatCount="indefinite"/>
    </path>
  </g>
  <text x="193" y="42" class="eyebrow" text-anchor="start">Hakuryu</text>

  <!-- Left balancing trio of pastel sunlit bubbles (cyan + mint + blush) -->
  <circle cx="80" cy="76" r="5.6" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.9"/>
  <circle cx="66" cy="63" r="3.2" fill="{t["blush"]}" opacity="0.72"/>
  <circle cx="94" cy="86" r="2.6" fill="{t["mint"]}" opacity="0.72"/>
  <g transform="translate(95, 59) scale(0.76)" fill="{t["cyan"]}" opacity="0.85">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.8s" repeatCount="indefinite"/></path>
  </g>

  <!-- Plump bolded hand-crafted display wordmark with crisp 3D sky offset shadow -->
  <text x="186.5" y="95" class="name-shadow">白龙</text>
  <text x="184" y="92.5" class="name">白龙</text>

  <!-- Right floating cute 3-eyed black cat -->
{cat}

  <!-- Editorial poetic tagline folded cleanly into hero -->
  <circle cx="14" cy="121" r="1.6" fill="{t["cyan"]}" opacity="0.55"/>
  <text x="180" y="125" class="tagline">让 <tspan class="tag-en">Agent</tspan> 记得走过的路，也让工具安静地解决问题。</text>
  <circle cx="346" cy="121" r="1.6" fill="{t["blush"]}" opacity="0.55"/>
</svg>
'''


def build_whisper_svg(theme_key: str) -> str:
    """Frosted sky-glass whisper ribbon with stepped SMIL typewriter, left-anchored for balanced composition."""
    t = THEMES[theme_key]
    ff = font_face_css("whisper_mono", "whisper_cn")
    font_size = 12.6
    slot = 4.4
    total = slot * len(WHISPERS)
    anchor_x = 38.0

    def char_width(ch: str) -> float:
        if ord(ch) > 0x2E80:
            return 14.2
        return 7.65

    def kt(sec: float) -> str:
        return f"{min(1.0, max(0.0, sec / total)):.6f}"

    masks_xml = []
    groups_xml = []

    for idx, text in enumerate(WHISPERS):
        is_cn = any(ord(ch) > 0x2E80 for ch in text)
        line_cls = "line-cn" if is_cn else "line"

        cum = [0.0]
        for ch in text:
            cum.append(round(cum[-1] + char_width(ch), 2))
        n = len(text)

        tspans = []
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            cx = round(anchor_x + (cum[i] + cum[i + 1]) / 2.0, 2)
            tspans.append(f'<tspan x="{cx:.2f}">{escape(ch)}</tspan>')
        tspans_str = "".join(tspans)

        s0 = idx * slot
        type_dur = 1.90
        hold_end = s0 + 3.50
        erase_end = s0 + 4.18
        slot_end = s0 + 4.30

        times: list[float] = []
        w_vals: list[float] = []
        c_vals: list[str] = []

        if idx == 0:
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

        for step in range(first_step, n + 1):
            ts = s0 + (type_dur * step / n)
            w = cum[step]
            times.append(ts)
            w_vals.append(round(w + 1.0, 2))
            c_vals.append(f"{round(w + 2.0, 2)} 0")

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
            f'      <rect x="{anchor_x - 1.0:.2f}" y="0" width="{init_w:.2f}" height="38" fill="#FFFFFF">\n'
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
            f'    <text y="22.5" class="{line_cls}" mask="url(#tm{idx})">{tspans_str}</text>\n'
            f'    <rect class="cursor" x="{anchor_x:.2f}" y="10.5" width="2" height="15" rx="1">\n'
            f'      <animateTransform attributeName="transform" type="translate" dur="{total:.1f}s" calcMode="discrete" repeatCount="indefinite"\n'
            f'                        values="{c_str}" keyTimes="{kt_str}"/>\n'
            f'      <animate attributeName="opacity" values="1;0;1" dur="0.78s" calcMode="discrete" repeatCount="indefinite"/>\n'
            f'    </rect>\n'
            f'  </g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="38" viewBox="0 0 420 38" role="img" aria-label="白龙的动态打字介绍">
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
      font-size: 13.6px;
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

  <!-- Frosted sky-glass whisper ribbon with delicate offset shadow -->
  <rect x="6" y="6" width="408" height="30" rx="15" fill="{t["card_shadow"]}" opacity="0.75"/>
  <rect x="4" y="3" width="408" height="30" rx="15" fill="{t["glass_bg"]}" stroke="{t["glass_border"]}" stroke-width="1.1"/>

  <!-- Left gently breathing sparkle anchor -->
  <g transform="translate(22, 18) scale(0.92)" fill="{t["cyan"]}">
    <path d="{SPARKLE}">
      <animate attributeName="opacity" values="0.45;1;0.45" dur="3.0s" repeatCount="indefinite"/>
    </path>
  </g>

  <!-- Right subtle pastel cat-paw stamp -->
  <g transform="translate(396, 18.5) rotate(12) scale(0.46)" fill="{t["cyan"]}" opacity="0.32">
    <ellipse cx="0" cy="5.5" rx="7.5" ry="5.5"/>
    <circle cx="-8.5" cy="-2" r="3.1"/>
    <circle cx="-2.8" cy="-6.4" r="3.2"/>
    <circle cx="3.2" cy="-6.2" r="3.2"/>
    <circle cx="8.6" cy="-1.8" r="3.0"/>
  </g>

{chr(10).join(groups_xml)}
</svg>
'''


def build_sns_btn_svg(theme_key: str, short_label: str, aria_label: str, icon_svg: str) -> str:
    """amashiro.com acrylic keycap cyan square with crystal sheen & offset shadow + Quicksand label (58x62)."""
    t = THEMES[theme_key]
    ff = font_face_css("sns_en")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="58" height="62" viewBox="0 0 58 62" role="img" aria-label="{escape(aria_label)}">
  <defs>
    <clipPath id="btn-clip"><rect x="9" y="3" width="38" height="38" rx="11"/></clipPath>
    <linearGradient id="btn-grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["cyan"]}"/>
      <stop offset="100%" stop-color="{t["cyan_deep"] if theme_key == 'light' else t["cyan"]}" stop-opacity="0.92"/>
    </linearGradient>
  </defs>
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
  <rect x="12.5" y="7" width="38" height="38" rx="11" fill="{t["cyan_shadow"]}"/>
  <rect x="9" y="3" width="38" height="38" rx="11" fill="url(#btn-grad)"/>
  <!-- Subtle diagonal acrylic sheen -->
  <path d="M9,3 L35,3 L9,29 Z" fill="#FFFFFF" opacity="0.16" clip-path="url(#btn-clip)"/>
  <g transform="translate(19, 13)" fill="#FFFFFF" stroke="#FFFFFF">{icon_svg}</g>
  <text x="29" y="56.5" class="lbl">{escape(short_label)}</text>
</svg>
'''


def build_section_rule_svg(theme_key: str, en_label: str, cn_label: str) -> str:
    """Centered 340px amashiro-style cyan winged sparkle title with pastel micro-dots."""
    t = THEMES[theme_key]
    ff = font_face_css("sec_en", "sec_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="38" viewBox="0 0 340 38" role="img" aria-label="{escape(en_label)} {escape(cn_label)}">
  <defs>
    <linearGradient id="wl" x1="12" y1="0" x2="102" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="wr" x1="238" y1="0" x2="328" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .en {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12.2px;
      font-weight: 700;
      letter-spacing: 2.8px;
      fill: {t["cyan"]};
      text-anchor: middle;
    }}
    .cn {{
      font-family: "AtXiaoWei", "ZCOOL XiaoWei", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 12px;
      font-weight: 400;
      letter-spacing: 1.8px;
      fill: {t["muted"]};
      text-anchor: middle;
    }}
  </style>
  <line x1="12" y1="13" x2="96" y2="13" stroke="url(#wl)" stroke-width="1.2" stroke-linecap="round"/>
  <circle cx="101" cy="13" r="1.5" fill="{t["mint"]}" opacity="0.85"/>
  <g transform="translate(110, 13) scale(0.78)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <text x="170" y="17" class="en">{escape(en_label)}</text>
  <g transform="translate(230, 13) scale(0.78)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <circle cx="239" cy="13" r="1.5" fill="{t["blush"]}" opacity="0.85"/>
  <line x1="244" y1="13" x2="328" y2="13" stroke="url(#wr)" stroke-width="1.2" stroke-linecap="round"/>
  <text x="170" y="34" class="cn">{escape(cn_label)}</text>
</svg>
'''


def build_profile_dossier_svg(theme_key: str) -> str:
    """FRAMELESS amashiro.com open STATUS + pastel-halo LIKES spread (360x248) — zero boxy cage!"""
    t = THEMES[theme_key]
    ff = font_face_css("dossier_en", "dossier_cn")
    medallions = [
        (
            68,
            "Memory",
            t["cyan"],
            t["cyan_soft"],
            f'<circle cx="0" cy="-6.5" r="2.6" stroke="{t["cyan"]}"/><circle cx="-7.5" cy="5" r="2.3"/><circle cx="7.5" cy="5" r="2.3"/>'
            '<path d="M-1.5,-4.2 L-6,3 M1.5,-4.2 L6,3 M-5,5 L5,5"/>'
            f'<path d="M9,-9 C9.4,-7.5 10,-6.9 11.5,-6.5 C10,-6.1 9.4,-5.5 9,-4 C8.6,-5.5 8,-6.1 6.5,-6.5 C8,-6.9 8.6,-7.5 9,-9 Z" fill="{t["cyan"]}" stroke="none"/>',
        ),
        (
            180,
            "Win32 Tools",
            t["mint"],
            t["mint_soft"],
            '<path d="M0,-10 L8,-6.8 V0.5 C8,5.5 4.6,9.2 0,10.8 C-4.6,9.2 -8,5.5 -8,0.5 V-6.8 Z"/>'
            f'<rect x="-3.2" y="-0.6" width="6.4" height="5.2" rx="1.2" stroke="{t["mint"]}"/>'
            f'<path d="M-1.8,-0.6 V-2.6 A1.8,1.8 0 0 1 1.8,-2.6 V-0.6" stroke="{t["mint"]}"/>',
        ),
        (
            292,
            "Nachoneko",
            t["blush"],
            t["blush_soft"],
            '<path d="M-9,5 L-7,-6.5 L-2,-2.2 Q0,-3 2,-2.2 L7,-6.5 L9,5 C9,9.5 5,11 0,11 C-5,11 -9,9.5 -9,5 Z"/>'
            '<path d="M-4.2,3.2 Q-3,2 -1.8,3.2 M1.8,3.2 Q3,2 4.2,3.2"/>'
            '<path d="M-1.8,6.2 Q0,7.8 1.8,6.2"/>'
            f'<circle cx="-5.5" cy="5.8" r="1.5" fill="{t["blush"]}" stroke="none" opacity="0.9"/>'
            f'<circle cx="5.5" cy="5.8" r="1.5" fill="{t["blush"]}" stroke="none" opacity="0.9"/>'
            f'<circle cx="5.4" cy="-3.2" r="1.3" fill="{t["cyan"]}" stroke="none"/>',
        ),
    ]
    med_xml = []
    for cx, label, acc, soft, icon in medallions:
        med_xml.append(
            f'  <circle cx="{cx + 2}" cy="187" r="27" fill="{t["card_shadow"]}" opacity="0.85"/>\n'
            f'  <circle cx="{cx}" cy="184" r="27" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.3"/>\n'
            f'  <circle cx="{cx}" cy="184" r="21.5" fill="{soft}" opacity="0.82"/>\n'
            f'  <g transform="translate({cx}, 184)" fill="none" stroke="{t["ink"]}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">{icon}</g>\n'
            f'  <text x="{cx}" y="227" class="med-lbl" text-anchor="middle">{escape(label)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="248" viewBox="0 0 360 248" role="img" aria-label="白龙 STATUS 与 LIKES">
  <defs>
    <radialGradient id="pd-wash" cx="22%" cy="22%" r="68%">
      <stop offset="0%" stop-color="{t["canvas_wash"]}" stop-opacity="0.95"/>
      <stop offset="70%" stop-color="{t["canvas_wash"]}" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="{t["canvas_wash"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
{ff}
    text {{ font-family: "AtQuick", "AtMarker", -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif; }}
    .sec {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11.2px; font-weight: 700; letter-spacing: 2.2px; fill: {t["cyan"]}; }}
    .key {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.8px; font-weight: 700; letter-spacing: 1px; fill: {t["cyan"]}; }}
    .val {{ font-family: "AtQuick", "AtMarker", sans-serif; font-size: 12.2px; font-weight: 700; fill: {t["ink"]}; }}
    .val-cn {{ font-family: "AtMarker", "LXGW Marker Gothic", sans-serif; font-size: 12.4px; font-weight: 400; fill: {t["ink"]}; }}
    .med-lbl {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11.4px; font-weight: 700; fill: {t["body"]}; }}
  </style>

  <!-- Soft frameless cloud-watercolor halo drifting behind open STATUS spread -->
  <ellipse cx="105" cy="64" rx="115" ry="62" fill="url(#pd-wash)"/>
  <circle cx="332" cy="52" r="3" fill="{t["cyan"]}" opacity="0.22"/>
  <circle cx="322" cy="62" r="1.8" fill="{t["blush"]}" opacity="0.32"/>

  <!-- STATUS section (open hairline like amashiro.com) -->
  <text x="18" y="24" class="sec">STATUS</text>
  <line x1="12" y1="32" x2="346" y2="32" stroke="{t["cyan"]}" stroke-width="1.15" opacity="0.78"/>
  <g transform="translate(12, 32)" fill="{t["cyan"]}">
    <path d="M0,-4.2 C0.45,-1.3 1.3,-0.45 4.2,0 C1.3,0.45 0.45,1.3 0,4.2 C-0.45,1.3 -1.3,0.45 -4.2,0 C-1.3,-0.45 -0.45,-1.3 0,-4.2 Z"/>
  </g>

  <text x="18" y="57" class="key">ROLE</text>
  <text x="86" y="57" class="val">Agent &amp; Windows <tspan class="val-cn">开发者</tspan></text>
  <text x="18" y="81" class="key">FOCUS</text>
  <text x="86" y="81" class="val">Agent Memory · RAG · Eval</text>
  <text x="18" y="105" class="key">STACK</text>
  <text x="86" y="105" class="val">Python · TS · C++ · PowerShell</text>

  <!-- LIKES section -->
  <text x="18" y="136" class="sec">LIKES</text>
  <line x1="12" y1="144" x2="346" y2="144" stroke="{t["cyan"]}" stroke-width="1.15" opacity="0.78"/>
  <g transform="translate(12, 144)" fill="{t["cyan"]}">
    <path d="M0,-4.2 C0.45,-1.3 1.3,-0.45 4.2,0 C1.3,0.45 0.45,1.3 0,4.2 C-0.45,1.3 -1.3,0.45 -4.2,0 C-1.3,-0.45 -0.45,-1.3 0,-4.2 Z"/>
  </g>

{chr(10).join(med_xml)}
</svg>
'''


def build_profile_nacho_svg(theme_key: str, sticker_uri: str) -> str:
    """FRAMELESS open illustrated Nachoneko companion scene with floating speech note & sunlit cloud aura."""
    t = THEMES[theme_key]
    ff = font_face_css("nacho_en", "nacho_cn", "nacho_mono", "nacho_sign")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="248" viewBox="0 0 360 248" role="img" aria-label="关于白龙与 Nachoneko">
  <defs>
    <radialGradient id="nacho-aura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.22"/>
      <stop offset="58%" stop-color="{t["canvas_wash"]}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{t["canvas_wash"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nacho-blush" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["blush"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["blush"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
{ff}
    .tag {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.6px; font-weight: 700; letter-spacing: 2.2px; fill: {t["cyan"]}; }}
    .quote-b {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 14.4px; font-weight: 400; letter-spacing: 0.4px; fill: {t["ink"]}; stroke: {t["ink"]}; stroke-width: 0.38; paint-order: stroke; }}
    .quote {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 12.6px; font-weight: 400; letter-spacing: 0.25px; fill: {t["body"]}; }}
    .motto {{ font-family: "AtMono", "JetBrains Mono", monospace; font-size: 8.1px; font-weight: 500; fill: {t["muted"]}; }}
    .autograph {{ font-family: "AtCaveat", "Caveat", cursive; font-size: 13.2px; font-weight: 600; fill: {t["muted"]}; }}
  </style>

  <!-- Open sunlit organic cloud aura floating behind Nachoneko (no outer box!) -->
  <ellipse cx="268" cy="112" rx="90" ry="86" fill="url(#nacho-aura)"/>
  <ellipse cx="298" cy="166" rx="52" ry="38" fill="url(#nacho-blush)"/>

  <!-- Delicate floating pawprint & 3-color Nacho sparkles -->
  <g transform="translate(332, 26) rotate(16) scale(0.72)" fill="{t["cyan"]}" opacity="0.22">
    <ellipse cx="0" cy="6" rx="8" ry="6"/>
    <circle cx="-9" cy="-2" r="3.4"/>
    <circle cx="-3" cy="-6.8" r="3.5"/>
    <circle cx="3.6" cy="-6.5" r="3.5"/>
    <circle cx="9.2" cy="-1.8" r="3.3"/>
  </g>
  <g transform="translate(219, 24) scale(0.82)" fill="{t["cyan"]}" opacity="0.88">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.35;1;0.35" dur="3.4s" repeatCount="indefinite"/></path>
  </g>
  <g transform="translate(342, 134) scale(0.58)" fill="{t["mint"]}" opacity="0.82">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.25;0.95;0.25" dur="4.1s" repeatCount="indefinite"/></path>
  </g>
  <circle cx="222" cy="186" r="3.2" fill="{t["blush"]}" opacity="0.62"/>
  <circle cx="328" cy="182" r="2.2" fill="{t["cyan"]}" opacity="0.45"/>

  <!-- Tactile paper-cut speech bubble floating cleanly beside Nachoneko -->
  <path d="M26,20 H188 Q200,20 200,32 V94 L211,103 L200,112 V166 Q200,178 188,178 H26 Q14,178 14,166 V32 Q14,20 26,20 Z"
        fill="{t["card_shadow"]}"/>
  <path d="M22,16 H184 Q196,16 196,28 V90 L207,99 L196,108 V162 Q196,174 184,174 H22 Q10,174 10,162 V28 Q10,16 22,16 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.25"/>
  <text x="25" y="39" class="tag">ABOUT ME</text>
  <line x1="25" y1="46" x2="92" y2="46" stroke="{t["cyan"]}" stroke-width="1" opacity="0.5"/>
  <text x="25" y="68" class="quote-b">你好，我是白龙</text>
  <text x="25" y="92" class="quote">比起堆叠功能，更在意系统</text>
  <text x="25" y="112" class="quote">能否真正复用过去的经验，</text>
  <text x="25" y="132" class="quote">也偏爱原生、克制、随时可</text>
  <text x="25" y="152" class="quote">回退的工具与清亮猫系世界。</text>

  <!-- Free-floating smiling Nachoneko with gentle fuwafuwa bobbing -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -4.5;0 0" dur="3.4s"
                      calcMode="spline" keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>
    <image href="{sticker_uri}" x="210" y="28" width="138" height="168" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Open editorial bottom strip with whisper-light dotted divider -->
  <line x1="12" y1="210" x2="348" y2="210" stroke="{t["divider"]}" stroke-width="1.1" stroke-dasharray="3 4"/>
  <text x="12" y="231" class="motto">Context first · Evidence driven · Reversible</text>
  <text x="336" y="232" class="autograph" text-anchor="end">Insp. Nachoneko</text>
  <g transform="translate(343.5, 229)" fill="{t["blush"]}" opacity="0.92"><path d="{HEART}"/></g>
</svg>
'''


def build_flagship_work_svg(theme_key: str, cfg: dict) -> str:
    """Tier-1 Flagship work card (360x146): accent-tinted medallion & pill, bespoke line-art watermark, clickable arrow."""
    t = THEMES[theme_key]
    acc_key = cfg["accent"]
    acc = t[acc_key]
    acc_deep = t[f"{acc_key}_deep"]
    acc_soft = t[f"{acc_key}_soft"]
    ff = font_face_css("works_title", "works_pill", "works_mono", f"work_{cfg['slug']}_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="146" viewBox="0 0 360 146" role="img" aria-labelledby="wt wd">
  <title id="wt">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="wd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
    <clipPath id="wk-clip"><rect x="1" y="1" width="353" height="138" rx="16"/></clipPath>
  </defs>
  <style>
{ff}
    .w-title {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 16.5px; font-weight: 700; letter-spacing: -0.2px; fill: {t["ink"]}; }}
    .w-sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.8px; font-weight: 400; fill: {t["muted"]}; }}
    .w-body {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 12px; font-weight: 400; fill: {t["body"]}; }}
    .w-pill {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.4px; font-weight: 700; fill: {acc_deep}; }}
    .w-meta {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 10px; font-weight: 500; fill: {t["muted"]}; }}
  </style>

  <rect x="5" y="6" width="353" height="138" rx="16" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="353" height="138" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Pastel corner cloud wash & bespoke project decorative line-art -->
  <g clip-path="url(#wk-clip)">
    <path d="M232,1 L354,1 L354,84 Q292,70 258,36 Q242,18 232,1 Z" fill="{acc_soft}" opacity="0.88"/>
    {cfg["bg_art"].format(acc=acc, soft=acc_soft)}
  </g>

  <!-- Subtle top-left accent marker dash -->
  <rect x="20" y="1" width="34" height="2.6" rx="1.3" fill="{acc}" opacity="0.85"/>

  <!-- Circular pastel-halo line-art medallion -->
  <circle cx="38" cy="38" r="20" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.25"/>
  <circle cx="38" cy="38" r="15.5" fill="{acc_soft}" opacity="0.72"/>
  <g transform="translate(38, 38)" fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"].format(acc=acc, blush=t["blush"])}
  </g>

  <text x="68" y="35" class="w-title">{escape(cfg["title"])}</text>
  <text x="68" y="51" class="w-sub">{escape(cfg["subtitle"])}</text>

  <!-- Harmonious pastel language capsule -->
  <rect x="{cfg["pill_x"]}" y="22" width="{cfg["pill_w"]}" height="20" rx="10" fill="{acc_soft}" stroke="{acc}" stroke-opacity="0.28" stroke-width="0.9"/>
  <text x="{cfg["pill_x"] + cfg["pill_w"] / 2:.1f}" y="35.5" class="w-pill" text-anchor="middle">{escape(cfg["lang"])}</text>

  <text x="22" y="82" class="w-body">{escape(cfg["line1"])}</text>
  <text x="22" y="101" class="w-body">{escape(cfg["line2"])}</text>

  <line x1="22" y1="112" x2="334" y2="112" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="22" y="128" class="w-meta">{escape(cfg["meta"])}</text>

  <!-- Crisp clickable external arrow cue -->
  <g transform="translate(329, 124)" fill="none" stroke="{acc}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" opacity="0.82">
    <path d="M-3.5,3.5 L3.5,-3.5 M-1.5,-3.5 H3.5 V1.5"/>
  </g>
</svg>
'''


def build_companion_work_svg(theme_key: str, cfg: dict) -> str:
    """Tier-2 Sleek companion work card (360x124): accent-tinted medallion, bespoke corner watermark, clickable arrow."""
    t = THEMES[theme_key]
    acc_key = cfg["accent"]
    acc = t[acc_key]
    acc_deep = t[f"{acc_key}_deep"]
    acc_soft = t[f"{acc_key}_soft"]
    ff = font_face_css("works_title", "works_pill", f"work_{cfg['slug']}_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="124" viewBox="0 0 360 124" role="img" aria-labelledby="ct cd">
  <title id="ct">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="cd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
    <clipPath id="ck-clip"><rect x="1" y="1" width="354" height="117" rx="14"/></clipPath>
  </defs>
  <style>
{ff}
    .w-title {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 15.5px; font-weight: 700; letter-spacing: -0.2px; fill: {t["ink"]}; }}
    .w-sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.6px; font-weight: 400; fill: {t["muted"]}; }}
    .w-body {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 11.8px; font-weight: 400; fill: {t["body"]}; }}
    .w-lang {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.2px; font-weight: 700; fill: {acc_deep}; }}
  </style>

  <rect x="4" y="5" width="354" height="117" rx="14" fill="{t["card_shadow"]}"/>
  <rect x="1" y="1" width="354" height="117" rx="14" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.15"/>

  <g clip-path="url(#ck-clip)">
    <path d="M254,1 L355,1 L355,66 Q306,56 278,28 Q264,14 254,1 Z" fill="{acc_soft}" opacity="0.65"/>
    {cfg["bg_art"].format(acc=acc, soft=acc_soft)}
  </g>

  <circle cx="34" cy="33" r="16.5" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.2"/>
  <circle cx="34" cy="33" r="12.5" fill="{acc_soft}" opacity="0.72"/>
  <g transform="translate(34, 33) scale(0.86)" fill="none" stroke="{t["ink"]}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"].format(acc=acc, blush=t["blush"])}
  </g>

  <text x="60" y="31" class="w-title">{escape(cfg["title"])}</text>
  <text x="60" y="46" class="w-sub">{escape(cfg["subtitle"])}</text>

  <rect x="{cfg["pill_x"]}" y="19" width="{cfg["pill_w"]}" height="19" rx="9.5" fill="{acc_soft}" stroke="{acc}" stroke-opacity="0.26" stroke-width="0.9"/>
  <text x="{cfg["pill_x"] + cfg["pill_w"] / 2:.1f}" y="31.8" class="w-lang" text-anchor="middle">{escape(cfg["lang"])}</text>

  <text x="20" y="75" class="w-body">{escape(cfg["line1"])}</text>
  <text x="20" y="95" class="w-body">{escape(cfg["line2"])}</text>

  <g transform="translate(334, 98)" fill="none" stroke="{acc}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.75">
    <path d="M-3,3 L3,-3 M-1.2,-3 H3 V1.2"/>
  </g>
</svg>
'''


def build_signoff_svg(theme_key: str) -> str:
    """amashiro.com Hennyano-style balloon with plump ZCOOL KuaiLe farewell + 3-color starlight floating cat (356x96)."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(298, 52, 0.96, t, animate=True)
    ff = font_face_css("signoff_sub", "signoff_main")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="356" height="96" viewBox="0 0 356 96" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <style>
{ff}
    .b-sub {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 11.8px; font-weight: 400; letter-spacing: 0.4px; fill: {t["muted"]}; text-anchor: middle; }}
    .b-main {{ font-family: "AtKuaiLe", "ZCOOL KuaiLe", sans-serif; font-size: 17.5px; font-weight: 400; letter-spacing: 1.2px; fill: {t["ink"]}; stroke: {t["ink"]}; stroke-width: 0.6; stroke-linejoin: round; paint-order: stroke; text-anchor: middle; }}
  </style>

  <!-- Soft offset shadow behind speech balloon -->
  <path d="M25,19 H237 Q249,19 249,31 V46 L260,52 L249,58 V70 Q249,82 237,82 H25 Q13,82 13,70 V31 Q13,19 25,19 Z"
        fill="{t["card_shadow"]}"/>
  <path d="M22,15 H234 Q246,15 246,27 V42 L257,48 L246,54 V66 Q246,78 234,78 H22 Q10,78 10,66 V27 Q10,15 22,15 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.25"/>
  <text x="122" y="39" class="b-sub">谢谢你路过这间小小的代码房间</text>
  <g transform="translate(216.5, 36.2)" fill="{t["blush"]}" opacity="0.92"><path d="{HEART}"/></g>
  <text x="128" y="63.5" class="b-main">またね，下一段记忆见</text>

  <!-- Three pastel sparkles mirroring the 3-eyed cat's glowing eyes (cyan, mint, blush) -->
  <g transform="translate(328, 22) scale(0.74)" fill="{t["cyan"]}">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;1;0.3" dur="3.2s" repeatCount="indefinite"/></path>
  </g>
  <g transform="translate(268, 22) scale(0.55)" fill="{t["mint"]}">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.25;0.95;0.25" dur="3.9s" repeatCount="indefinite"/></path>
  </g>
  <circle cx="336" cy="72" r="2.6" fill="{t["blush"]}" opacity="0.72"/>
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
        "accent": "cyan",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎 · Agent Memory",
        "lang": "Python",
        "pill_x": 280,
        "pill_w": 56,
        "line1": "双轨长期记忆引擎，覆盖经验回想与印象整合，",
        "line2": "让 LLM Agent 在后续任务中直接复用过去经验。",
        "meta": "Agent Memory · RAG · Zero-Dependency",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="1" opacity="0.18">'
            '<path d="M276,60 L306,42 L338,54 M306,42 L322,18 M288,16 L306,42"/>'
            '<circle cx="276" cy="60" r="2.6" fill="{acc}"/>'
            '<circle cx="306" cy="42" r="3.4" fill="{acc}"/>'
            '<circle cx="338" cy="54" r="2.4" fill="{acc}"/>'
            '<circle cx="322" cy="18" r="2.2" fill="{acc}"/>'
            '</g>'
        ),
        "icon": (
            '<circle cx="0" cy="-6" r="2.3" stroke="{acc}"/><circle cx="-6.8" cy="4.8" r="2.1"/><circle cx="6.8" cy="4.8" r="2.1"/>'
            '<path d="M-1.4,-3.8 L-5.4,2.8 M1.4,-3.8 L5.4,2.8 M-4.5,4.8 L4.5,4.8"/>'
        ),
    },
    {
        "slug": "updatelock",
        "accent": "mint",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫 · Native ACL",
        "lang": "C++",
        "pill_x": 290,
        "pill_w": 46,
        "line1": "基于原生 Win32 API 与 NTFS ACL 的更新守卫，",
        "line2": "安静暂停或恢复微信等软件自动更新，清晰可逆。",
        "meta": "Win32 API · NTFS ACL · PowerShell",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="1" opacity="0.18">'
            '<circle cx="336" cy="18" r="26"/>'
            '<circle cx="336" cy="18" r="42" stroke-dasharray="4 4"/>'
            '<circle cx="336" cy="18" r="58" opacity="0.65"/>'
            '</g>'
        ),
        "icon": (
            '<path d="M0,-9 L7.2,-6 V0.6 C7.2,5 4.2,8.4 0,9.8 C-4.2,8.4 -7.2,5 -7.2,0.6 V-6 Z"/>'
            '<path d="M-2.6,0.8 L-0.6,2.8 L3.2,-1.4" stroke="{acc}"/>'
        ),
    },
]

COMPANION_WORKS = [
    {
        "slug": "dsh",
        "accent": "peri",
        "title": "DeepSeek Harness",
        "subtitle": "工程编排 & 安全门禁双插件",
        "lang": "TypeScript",
        "pill_x": 266,
        "pill_w": 72,
        "line1": "面向 AI 研发流程的控制面双插件：支持 /mission",
        "line2": "任务编排发布门禁，以及 /security 策略评估裁决。",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="1" opacity="0.16">'
            '<path d="M294,48 H318 V32 H346 M318,48 V64 H348"/>'
            '<circle cx="294" cy="48" r="2.2" fill="{acc}"/>'
            '<circle cx="318" cy="48" r="2.2" fill="{acc}"/>'
            '</g>'
        ),
        "icon": (
            '<rect x="-8" y="-6.5" width="6" height="5" rx="1.4"/>'
            '<rect x="2" y="1.5" width="6" height="5" rx="1.4" stroke="{acc}"/>'
            '<circle cx="5" cy="-4" r="2.2" stroke="{acc}"/>'
            '<path d="M-2,-4 H2.6 M-5,-1.5 V4 H2"/>'
        ),
    },
    {
        "slug": "kipfel",
        "accent": "blush",
        "title": "Kipfel Wardrobe",
        "subtitle": "L4D2 创意工坊装扮管理工具",
        "lang": "Python",
        "pill_x": 282,
        "pill_w": 56,
        "line1": "L4D2 Kipfel 模组桌面端装扮管理工具，支持",
        "line2": "实时 3D 预览、配饰开关、染色、夜光与一键恢复。",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="1" opacity="0.2">'
            '<polygon points="324,34 340,43 340,61 324,70 308,61 308,43"/>'
            '<path d="M324,34 V52 M324,52 L340,43 M324,52 L308,43"/>'
            '</g>'
        ),
        "icon": (
            '<path d="M0,-8.5 L7.2,-4.2 V4.2 L0,8.5 L-7.2,4.2 V-4.2 Z"/>'
            '<path d="M0,-8.5 V0 M0,0 L7.2,-4.2 M0,0 L-7.2,-4.2 M0,0 V8.5" stroke="{acc}"/>'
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
        for cfg in FLAGSHIP_WORKS:
            write_svg(ASSETS_DIR / f"work-{cfg['slug']}-{theme}.svg", build_flagship_work_svg(theme, cfg))
        for cfg in COMPANION_WORKS:
            write_svg(ASSETS_DIR / f"work-{cfg['slug']}-{theme}.svg", build_companion_work_svg(theme, cfg))
        write_svg(ASSETS_DIR / f"signoff-{theme}.svg", build_signoff_svg(theme))


if __name__ == "__main__":
    main()
