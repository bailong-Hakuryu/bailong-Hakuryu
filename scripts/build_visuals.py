#!/usr/bin/env python3
"""Build 'Nacho Sky Atelier' visual assets inspired by amashiro.com/profile/.

Visual DNA:
- Luminous Sky Cyan (#1DB7E8 / #38C6F0) + Deep Ink Navy (#223244 / #EFF7FB)
  + Airy Cloud Wash (#EAF7FD / #142436).
- Signature motifs: cyan sparkle-rule headers (✦ + thin cyan line), circular
  line-art medallions, offset-shadow cyan square SNS buttons, gentle fuwafuwa
  floating three-eyed spirit cat (original vector) + user's own Nachoneko sticker.
- Desktop + Mobile 1:1 legibility: every card/panel with body text is <= 360px wide
  so desktop pairs sit flush side-by-side (728px) and 375px phones wrap cleanly at
  ~95-100% native scale.
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, features

ASSETS_DIR = Path("assets")

WHISPERS = [
    "Building long-term memory for agents",
    "Quiet, native, reversible tools for Windows",
    "代码、记忆，还有一点猫",
    "Context first · Evidence driven · Reversible",
    "Coding until Nachoneko says I'm doing well.",
    "One more clean commit won't hurt.",
]

THEMES = {
    "light": {
        "card_bg": "#FFFFFF",
        "cloud_wash": "#EAF7FD",
        "cloud_wash2": "#E0F3FC",
        "border": "#D4ECF7",
        "divider": "#E5F3FA",
        "ink": "#223244",
        "body": "#3B5268",
        "muted": "#72899E",
        "cyan": "#1DB7E8",
        "cyan_deep": "#1498C6",
        "cyan_soft": "#E6F6FD",
        "cyan_shadow": "#C5EBF9",
        "medallion_bg": "#FFFFFF",
        "medallion_ring": "#D5EAF5",
        "bubble_bg": "#F4FBFE",
        "bubble_border": "#CBE8F6",
        "cat_body": "#1E2630",
        "cat_ear_in": "#2D3846",
        "whisper": "#4A7288",
    },
    "dark": {
        "card_bg": "#0F1824",
        "cloud_wash": "#142638",
        "cloud_wash2": "#182F46",
        "border": "#1F354C",
        "divider": "#1B2E42",
        "ink": "#EFF7FB",
        "body": "#BDD0DF",
        "muted": "#7C97AE",
        "cyan": "#38C6F0",
        "cyan_deep": "#67D5F5",
        "cyan_soft": "#162C40",
        "cyan_shadow": "#103B52",
        "medallion_bg": "#122030",
        "medallion_ring": "#243D56",
        "bubble_bg": "#142233",
        "bubble_border": "#243F5A",
        "cat_body": "#1B2533",
        "cat_ear_in": "#3E5973",
        "whisper": "#8BC8DC",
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
    radius = 22 * scale

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    # Bright sunlit sky-cyan glass inner rim matching #1DB7E8 palette
    rim = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle(
        (2, 2, sw - 3, sh - 3),
        radius=radius - 2,
        outline=(150, 228, 250, 150),
        width=5,
    )
    rim = rim.resize((w, h), Image.Resampling.LANCZOS)
    out = Image.alpha_composite(out, rim)

    dst = ASSETS_DIR / "banner-framed.webp"
    out.save(dst, format="WEBP", quality=88, method=6)
    print(f"WEBP OK: {dst} ({w}x{h}, {dst.stat().st_size} bytes)")


def load_sticker_data_uri() -> str:
    raw = (ASSETS_DIR / "nachoneko-sticker.png").read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


def three_eyed_cat_svg(x: float, y: float, scale: float, t: dict, animate: bool = True) -> str:
    """Original plump 3-eyed black spirit-cat vector with gentle fuwafuwa bobbing."""
    anim = (
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 -4;0 0" dur="2.8s" calcMode="spline" '
        'keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>'
        if animate
        else ""
    )
    return f'''  <g transform="translate({x}, {y}) scale({scale})">
    <g>
      {anim}
      <!-- Soft shadow ears & plump body -->
      <path d="M-19,-4 L-15,-20 L-5,-12 Q0,-14 5,-12 L15,-20 L19,-4 C23,8 17,18 0,18 C-17,18 -23,8 -19,-4 Z"
            fill="{t["cat_body"]}" stroke="{t["cat_ear_in"]}" stroke-width="1"/>
      <!-- Tiny cute paws -->
      <ellipse cx="-10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_body"]}"/>
      <ellipse cx="10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_body"]}"/>
      <!-- Three luminous pastel-cyan/mint/pink ring eyes -->
      <circle cx="-10.5" cy="2.5" r="4.1" fill="none" stroke="#5CE1FF" stroke-width="2.1"/>
      <circle cx="0" cy="1.8" r="4.3" fill="none" stroke="#A6F5D2" stroke-width="2.1"/>
      <circle cx="10.5" cy="2.5" r="4.1" fill="none" stroke="#F8B4D9" stroke-width="2.1"/>
    </g>
  </g>'''


def build_masthead_svg(theme_key: str) -> str:
    """amashiro.com-inspired masthead: wide-tracked cyan subtitle + bold chunky name + bobbing spirit cat."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(264, 46, 0.68, t, animate=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="82" viewBox="0 0 320 82" role="img" aria-label="白龙 Bailong Hakuryu">
  <style>
    .eyebrow {{
      font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 3.2px;
      fill: {t["cyan"]};
    }}
    .name {{
      font-family: "M PLUS 1p", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      font-size: 35px;
      font-weight: 800;
      letter-spacing: 7px;
      fill: {t["ink"]};
      text-anchor: middle;
    }}
  </style>

  <!-- Wide-tracked cyan subtitle with center sparkle -->
  <text x="148" y="18" class="eyebrow" text-anchor="end">Bailong</text>
  <g transform="translate(160, 14)" fill="{t["cyan"]}">
    <path d="{SPARKLE}">
      <animate attributeName="opacity" values="0.55;1;0.55" dur="3.2s" repeatCount="indefinite"/>
    </path>
  </g>
  <text x="172" y="18" class="eyebrow" text-anchor="start">Hakuryu</text>

  <!-- Bold rounded display name -->
  <text x="163" y="64" class="name">白龙</text>

  <!-- Floating cute 3-eyed black cat -->
{cat}
</svg>
'''


def build_whisper_svg(theme_key: str) -> str:
    """Borderless gentle crossfading subtitle — first phrase visible at t=0."""
    t = THEMES[theme_key]
    slot = 5.5
    total = slot * len(WHISPERS)

    def kt(sec: float) -> str:
        return f"{sec / total:.6f}"

    lines_xml = []
    for idx, text in enumerate(WHISPERS):
        if idx == 0:
            lines_xml.append(
                f'  <text x="180" y="17.5" class="line line-0" opacity="1">{escape(text)}'
                f'<animate attributeName="opacity" dur="{total:.1f}s" repeatCount="indefinite" '
                f'values="1;1;0;0;1" keyTimes="0;{kt(4.35)};{kt(5.25)};{kt(total - 0.85)};1"/>'
                f'</text>'
            )
        else:
            s0 = idx * slot
            lines_xml.append(
                f'  <text x="180" y="17.5" class="line line-{idx}" opacity="0">{escape(text)}'
                f'<animate attributeName="opacity" dur="{total:.1f}s" repeatCount="indefinite" '
                f'values="0;0;1;1;0;0" keyTimes="0;{kt(s0)};{kt(s0 + 0.85)};{kt(s0 + 4.35)};{kt(s0 + 5.25)};1"/>'
                f'</text>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="24" viewBox="0 0 360 24" role="img" aria-label="关于记忆、工具与猫的短句">
  <style>
    .line {{
      font-family: "Cascadia Code", "JetBrains Mono", "SFMono-Regular", Consolas, "PingFang SC", "Microsoft YaHei", monospace;
      font-size: 11.8px;
      font-weight: 500;
      fill: {t["whisper"]};
      text-anchor: middle;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .line {{ display: none; }}
      .line-0 {{ display: inline; opacity: 1 !important; }}
    }}
  </style>
{chr(10).join(lines_xml)}
</svg>
'''


def build_sns_btn_svg(theme_key: str, label: str, icon_svg: str) -> str:
    """amashiro.com signature offset-shadow sky-cyan rounded square SNS button (46x46)."""
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="46" height="46" viewBox="0 0 46 46" role="img" aria-label="{escape(label)}">
  <rect x="6" y="7" width="36" height="36" rx="10" fill="{t["cyan_shadow"]}"/>
  <rect x="3" y="3" width="36" height="36" rx="10" fill="{t["cyan"]}"/>
  <g transform="translate(12, 12)" fill="#FFFFFF" stroke="#FFFFFF">{icon_svg}</g>
</svg>
'''


def build_section_rule_svg(theme_key: str, en_label: str, cn_label: str) -> str:
    """Signature amashiro.com section header: cyan label + sparkle anchored on thin cyan hairline (340px)."""
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="30" viewBox="0 0 340 30" role="img" aria-label="{escape(en_label)} {escape(cn_label)}">
  <style>
    .en {{
      font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 1.6px;
      fill: {t["cyan"]};
    }}
    .cn {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 12px;
      font-weight: 600;
      fill: {t["muted"]};
    }}
  </style>
  <text x="16" y="15" class="en">{escape(en_label)}</text>
  <text x="334" y="15" class="cn" text-anchor="end">{escape(cn_label)}</text>
  <line x1="8" y1="23" x2="336" y2="23" stroke="{t["cyan"]}" stroke-width="1.2" opacity="0.85"/>
  <g transform="translate(7, 23)" fill="{t["cyan"]}">
    <path d="M0,-4.5 C0.5,-1.5 1.5,-0.5 4.5,0 C1.5,0.5 0.5,1.5 0,4.5 C-0.5,1.5 -1.5,0.5 -4.5,0 C-1.5,-0.5 -0.5,-1.5 0,-4.5 Z"/>
  </g>
</svg>
'''


def build_profile_dossier_svg(theme_key: str) -> str:
    """Left 360x236 amashiro.com-inspired STATUS + LIKES circular medallion dossier."""
    t = THEMES[theme_key]
    medallions = [
        (
            70,
            "Memory",
            '<circle cx="0" cy="-6.5" r="2.6"/><circle cx="-7.5" cy="5" r="2.3"/><circle cx="7.5" cy="5" r="2.3"/>'
            '<path d="M-1.5,-4.2 L-6,3 M1.5,-4.2 L6,3 M-5,5 L5,5"/>'
            '<path d="M9,-9 C9.4,-7.5 10,-6.9 11.5,-6.5 C10,-6.1 9.4,-5.5 9,-4 C8.6,-5.5 8,-6.1 6.5,-6.5 C8,-6.9 8.6,-7.5 9,-9 Z" fill="#1DB7E8" stroke="none"/>',
        ),
        (
            180,
            "Win32 Tools",
            '<path d="M0,-10 L8,-6.8 V0.5 C8,5.5 4.6,9.2 0,10.8 C-4.6,9.2 -8,5.5 -8,0.5 V-6.8 Z"/>'
            '<rect x="-3.2" y="-0.6" width="6.4" height="5.2" rx="1.2"/>'
            '<path d="M-1.8,-0.6 V-2.6 A1.8,1.8 0 0 1 1.8,-2.6 V-0.6"/>',
        ),
        (
            290,
            "Nachoneko",
            '<path d="M-9,5 L-7,-6.5 L-2,-2.2 Q0,-3 2,-2.2 L7,-6.5 L9,5 C9,9.5 5,11 0,11 C-5,11 -9,9.5 -9,5 Z"/>'
            '<path d="M-4,3.5 Q-2.8,2.2 -1.6,3.5 M1.6,3.5 Q2.8,2.2 4,3.5"/>'
            '<path d="M-1.8,6.2 Q0,7.8 1.8,6.2"/>',
        ),
    ]
    med_xml = []
    for cx, label, icon in medallions:
        med_xml.append(
            f'  <circle cx="{cx}" cy="176" r="26" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.3"/>\n'
            f'  <g transform="translate({cx}, 176)" fill="none" stroke="{t["ink"]}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">{icon}</g>\n'
            f'  <text x="{cx}" y="218" class="med-lbl" text-anchor="middle">{escape(label)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="236" viewBox="0 0 360 236" role="img" aria-label="白龙 STATUS 与 LIKES">
  <defs>
    <clipPath id="pd-clip"><rect x="0.8" y="0.8" width="358.4" height="234.4" rx="16"/></clipPath>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .sec {{ font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-size: 10.5px; font-weight: 700; letter-spacing: 1.5px; fill: {t["cyan"]}; }}
    .key {{ font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-size: 10.8px; font-weight: 700; letter-spacing: 0.7px; fill: {t["cyan"]}; }}
    .val {{ font-size: 12px; font-weight: 600; fill: {t["ink"]}; }}
    .med-lbl {{ font-size: 11px; font-weight: 600; fill: {t["body"]}; }}
  </style>

  <rect x="0.8" y="0.8" width="358.4" height="234.4" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <!-- Soft sky-cloud corner wave -->
  <path d="M0,0 L165,0 Q130,44 74,52 Q30,58 0,92 Z" fill="{t["cloud_wash"]}" clip-path="url(#pd-clip)"/>

  <!-- STATUS section -->
  <text x="26" y="29" class="sec">STATUS</text>
  <line x1="20" y1="36" x2="340" y2="36" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.75"/>
  <g transform="translate(20, 36)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

  <text x="26" y="58" class="key">ROLE</text>
  <text x="106" y="58" class="val">Agent &amp; Windows 开发者</text>
  <text x="26" y="79" class="key">FOCUS</text>
  <text x="106" y="79" class="val">Agent Memory · RAG · Eval</text>
  <text x="26" y="100" class="key">STACK</text>
  <text x="106" y="100" class="val">Python · TypeScript · C++ · PS</text>

  <!-- LIKES section -->
  <text x="26" y="130" class="sec">LIKES</text>
  <line x1="20" y1="137" x2="340" y2="137" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.75"/>
  <g transform="translate(20, 137)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

{chr(10).join(med_xml)}
</svg>
'''


def build_profile_nacho_svg(theme_key: str, sticker_uri: str) -> str:
    """Right 360x236 companion card featuring smiling Nachoneko sticker + warm speech bubble."""
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="236" viewBox="0 0 360 236" role="img" aria-label="关于白龙与 Nachoneko">
  <defs>
    <clipPath id="pn-clip"><rect x="0.8" y="0.8" width="358.4" height="234.4" rx="16"/></clipPath>
    <radialGradient id="nacho-sun" cx="76%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .tag {{ font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-size: 10px; font-weight: 700; letter-spacing: 2px; fill: {t["cyan"]}; }}
    .quote {{ font-size: 12px; font-weight: 500; fill: {t["body"]}; }}
    .quote-b {{ font-size: 12.2px; font-weight: 700; fill: {t["ink"]}; }}
    .credit {{ font-size: 10.2px; fill: {t["muted"]}; }}
  </style>

  <rect x="0.8" y="0.8" width="358.4" height="234.4" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <!-- Diagonal sunlit sky wash matching banner.jpg -->
  <path d="M185,0 L360,0 L360,236 L115,236 Z" fill="{t["cloud_wash"]}" opacity="0.65" clip-path="url(#pn-clip)"/>
  <rect x="0.8" y="0.8" width="358.4" height="234.4" rx="16" fill="url(#nacho-sun)" clip-path="url(#pn-clip)"/>

  <!-- Soft pawprints watermark in sky area -->
  <g transform="translate(324, 34) rotate(14) scale(0.75)" fill="{t["cyan"]}" opacity="0.16">
    <ellipse cx="0" cy="6" rx="8" ry="6"/>
    <circle cx="-9" cy="-2" r="3.4"/>
    <circle cx="-3" cy="-6.8" r="3.5"/>
    <circle cx="3.6" cy="-6.5" r="3.5"/>
    <circle cx="9.2" cy="-1.8" r="3.3"/>
  </g>
  <g transform="translate(216, 28) scale(0.75)" fill="{t["cyan"]}" opacity="0.7">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.6s" repeatCount="indefinite"/></path>
  </g>

  <!-- Speech bubble on left (amashiro balloon vibe) -->
  <path d="M30,24 H196 Q208,24 208,36 V154 Q208,166 196,166 H178 L184,176 L168,166 H30 Q18,166 18,154 V36 Q18,24 30,24 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.15"/>
  <text x="32" y="45" class="tag">ABOUT ME</text>
  <text x="32" y="69" class="quote-b">你好，我是白龙</text>
  <text x="32" y="92" class="quote">比起堆叠功能，更在意系统</text>
  <text x="32" y="111" class="quote">能否真正复用过去的经验，</text>
  <text x="32" y="130" class="quote">也偏爱原生、克制、随时可</text>
  <text x="32" y="149" class="quote">回退的工具与清亮猫系世界。</text>

  <!-- Smiling Nachoneko sticker with gentle fuwafuwa float -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="3.4s"
                      calcMode="spline" keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>
    <image href="{sticker_uri}" x="218" y="40" width="128" height="156" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Subtle bottom attribution -->
  <text x="22" y="216" class="credit">Context first · Evidence driven · Reversible</text>
  <text x="340" y="216" class="credit" text-anchor="end">Insp. Nachoneko ♡</text>
</svg>
'''


def build_work_card_svg(theme_key: str, cfg: dict) -> str:
    """Airy 360x136 sky-cyan Nacho work card with circular line-art medallion & crisp hierarchy."""
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="136" viewBox="0 0 360 136" role="img" aria-labelledby="wt wd">
  <title id="wt">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="wd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
    <clipPath id="wk-clip"><rect x="0.8" y="0.8" width="358.4" height="134.4" rx="16"/></clipPath>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .w-title {{ font-size: 15.5px; font-weight: 800; fill: {t["ink"]}; }}
    .w-sub {{ font-size: 10.8px; font-weight: 500; fill: {t["muted"]}; }}
    .w-body {{ font-size: 12.1px; font-weight: 400; fill: {t["body"]}; }}
    .w-pill {{ font-family: "Montserrat", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; font-size: 10px; font-weight: 700; fill: {t["cyan_deep"]}; }}
    .w-meta {{ font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; font-size: 10.4px; fill: {t["muted"]}; }}
  </style>

  <rect x="0.8" y="0.8" width="358.4" height="134.4" rx="16" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <path d="M250,0 L360,0 L360,72 Q305,62 272,32 Q256,16 250,0 Z" fill="{t["cloud_wash"]}" clip-path="url(#wk-clip)"/>

  <!-- Circular line-art medallion matching LIKES aesthetic -->
  <circle cx="38" cy="36" r="19" fill="{t["medallion_bg"]}" stroke="{t["medallion_ring"]}" stroke-width="1.25"/>
  <g transform="translate(38, 36)" fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"]}
  </g>

  <text x="68" y="33" class="w-title">{escape(cfg["title"])}</text>
  <text x="68" y="49" class="w-sub">{escape(cfg["subtitle"])}</text>

  <!-- Soft sky-cyan language tag -->
  <rect x="{cfg["pill_x"]}" y="20" width="{cfg["pill_w"]}" height="20" rx="10" fill="{t["cyan_soft"]}"/>
  <text x="{cfg["pill_x"] + cfg["pill_w"] / 2:.1f}" y="33.5" class="w-pill" text-anchor="middle">{escape(cfg["lang"])}</text>

  <!-- Description -->
  <text x="22" y="79" class="w-body">{escape(cfg["line1"])}</text>
  <text x="22" y="98" class="w-body">{escape(cfg["line2"])}</text>

  <!-- Footer tag line + sparkle -->
  <line x1="22" y1="109" x2="338" y2="109" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="22" y="125" class="w-meta">{escape(cfg["meta"])}</text>
  <g transform="translate(334, 121.5) scale(0.68)" fill="{t["cyan"]}" opacity="0.85">
    <path d="{SPARKLE}"/>
  </g>
</svg>
'''


def build_signoff_svg(theme_key: str) -> str:
    """amashiro.com Hennyano-style balloon + bobbing 3-eyed spirit cat farewell (340x86)."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(288, 46, 0.92, t, animate=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="86" viewBox="0 0 340 86" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <style>
    .b-sub {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 11px; fill: {t["muted"]}; text-anchor: middle; }}
    .b-main {{ font-family: "M PLUS 1p", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 15.5px; font-weight: 700; letter-spacing: 1px; fill: {t["ink"]}; text-anchor: middle; }}
  </style>

  <!-- Rounded speech balloon pointing right toward the floating cat -->
  <path d="M22,14 H228 Q240,14 240,26 V40 L250,46 L240,52 V62 Q240,74 228,74 H22 Q10,74 10,62 V26 Q10,14 22,14 Z"
        fill="{t["bubble_bg"]}" stroke="{t["bubble_border"]}" stroke-width="1.2"/>
  <text x="125" y="37" class="b-sub">谢谢你路过这间小小的代码房间 ♡</text>
  <text x="125" y="59" class="b-main">またね，下一段记忆见</text>

  <!-- Bobbing 3-eyed spirit cat -->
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

SIGNATURE_WORKS = [
    {
        "slug": "erii",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎 · Agent Memory",
        "lang": "Python",
        "pill_x": 284,
        "pill_w": 54,
        "line1": "双轨长期记忆引擎，覆盖经验回想与印象整合，",
        "line2": "让 LLM Agent 在后续任务中直接复用过去经验。",
        "meta": "Agent Memory · RAG · Zero-Dependency",
        "icon": (
            '<circle cx="0" cy="-6" r="2.3"/><circle cx="-6.8" cy="4.8" r="2.1"/><circle cx="6.8" cy="4.8" r="2.1"/>'
            '<path d="M-1.4,-3.8 L-5.4,2.8 M1.4,-3.8 L5.4,2.8 M-4.5,4.8 L4.5,4.8"/>'
        ),
    },
    {
        "slug": "updatelock",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫 · Native ACL",
        "lang": "C++",
        "pill_x": 294,
        "pill_w": 44,
        "line1": "基于原生 Win32 API 与 NTFS ACL 的更新守卫，",
        "line2": "安静暂停或恢复微信等软件自动更新，清晰可逆。",
        "meta": "Win32 API · NTFS ACL · PowerShell",
        "icon": (
            '<path d="M0,-9 L7.2,-6 V0.6 C7.2,5 4.2,8.4 0,9.8 C-4.2,8.4 -7.2,5 -7.2,0.6 V-6 Z"/>'
            '<path d="M-2.6,0.8 L-0.6,2.8 L3.2,-1.4"/>'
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
        write_svg(ASSETS_DIR / f"sns-blog-{theme}.svg", build_sns_btn_svg(theme, "Blog · 白龙.cn", ICON_BLOG))
        write_svg(ASSETS_DIR / f"sns-x-{theme}.svg", build_sns_btn_svg(theme, "X · @Hakuryubailong", ICON_X))
        write_svg(ASSETS_DIR / f"sns-mail-{theme}.svg", build_sns_btn_svg(theme, "Mail", ICON_MAIL))
        write_svg(ASSETS_DIR / f"profile-dossier-{theme}.svg", build_profile_dossier_svg(theme))
        write_svg(ASSETS_DIR / f"profile-nacho-{theme}.svg", build_profile_nacho_svg(theme, sticker_uri))
        write_svg(ASSETS_DIR / f"sec-works-{theme}.svg", build_section_rule_svg(theme, "WORKS", "正在做的事"))
        write_svg(ASSETS_DIR / f"sec-footprint-{theme}.svg", build_section_rule_svg(theme, "FOOTPRINT", "足迹与统计"))
        for work in SIGNATURE_WORKS:
            write_svg(ASSETS_DIR / f"work-{work['slug']}-{theme}.svg", build_work_card_svg(theme, work))
        write_svg(ASSETS_DIR / f"signoff-{theme}.svg", build_signoff_svg(theme))


if __name__ == "__main__":
    main()
