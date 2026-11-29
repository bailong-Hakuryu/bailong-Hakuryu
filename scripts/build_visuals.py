#!/usr/bin/env python3
"""Build cohesive 'Nachoneko Sunlit Ice-Blue Atelier' visual assets for the profile."""

from __future__ import annotations

from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, features

ASSETS_DIR = Path("assets")

PHRASES = [
    "Building long-term memory for agents",
    "Quiet, native, reversible tools for Windows",
    "Coding until Nachoneko says I'm doing well.",
    "Context first · Evidence driven · Reversible",
    "Powered by code, curiosity, and cat energy.",
    "Guarding releases & security with quiet rigor",
    "代码、记忆，还有一点猫",
    "sudo make me a better developer",
    "Writing code while waiting for headpats.",
    "Compiling experience into lasting memory...",
    "Probably polishing a tool at 3 AM.",
    "One more clean commit won't hurt.",
]

THEMES = {
    "light": {
        "card_bg_1": "#FBFDFF",
        "card_bg_2": "#F1F8FB",
        "pill_bg": "#F2F8FB",
        "pill_border": "#CBE0EC",
        "card_border": "#D4E5EF",
        "divider": "#E1EEF4",
        "title": "#1C2E3F",
        "subtitle": "#5A738B",
        "body": "#364F65",
        "muted": "#72899F",
        "chip_bg": "#E7F3F8",
        "chip_text": "#2E6D7F",
        "arrow_bg": "#EAF4F8",
        "arrow_fg": "#2F7F90",
        "hero_grad": ("#226A7D", "#49699A", "#5BAEC0"),
        "term_bg": "#F1F8FB",
        "term_border": "#CBE0EC",
        "term_text": "#2A6D7E",
        "cursor": "#2F7F90",
        "star": "#5FAFC0",
        "paw": "#72B8C4",
        "wave1": "#72B8C4",
        "wave2": "#536F9D",
        "wave3": "#2F7F90",
    },
    "dark": {
        "card_bg_1": "#121B27",
        "card_bg_2": "#0F1722",
        "pill_bg": "#142030",
        "pill_border": "#263B52",
        "card_border": "#23364B",
        "divider": "#1D2E42",
        "title": "#EAF2F8",
        "subtitle": "#8CA3BA",
        "body": "#B8CADB",
        "muted": "#758CA3",
        "chip_bg": "#1A2B3D",
        "chip_text": "#85CAD7",
        "arrow_bg": "#19293B",
        "arrow_fg": "#72B8C4",
        "hero_grad": ("#EDF7FA", "#9AD8E6", "#A9C0EA"),
        "term_bg": "#121D2B",
        "term_border": "#263B52",
        "term_text": "#9BD5E2",
        "cursor": "#72B8C4",
        "star": "#88CFDC",
        "paw": "#72B8C4",
        "wave1": "#72B8C4",
        "wave2": "#536F9D",
        "wave3": "#2F7F90",
    },
}

PAW_WATERMARK = """
    <g transform="translate({x}, {y}) rotate({rot}) scale({s})" fill="{color}" opacity="{op}">
      <ellipse cx="0" cy="7" rx="10" ry="7.5"/>
      <circle cx="-11" cy="-3" r="4.2"/>
      <circle cx="-3.8" cy="-8.5" r="4.4"/>
      <circle cx="4.5" cy="-8.2" r="4.4"/>
      <circle cx="11.2" cy="-2.5" r="4.1"/>
    </g>
"""

STAR_PATH = "M0,-7 C0.8,-2.2 2.2,-0.8 7,0 C2.2,0.8 0.8,2.2 0,7 C-0.8,2.2 -2.2,0.8 -7,0 C-2.2,-0.8 -0.8,-2.2 0,-7 Z"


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
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    # Subtle sunlit frosted inner glass rim
    rim = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rim)
    rdraw.rounded_rectangle(
        (3, 3, sw - 4, sh - 4),
        radius=radius - 2,
        outline=(192, 236, 248, 155),
        width=6,
    )
    rim = rim.resize((w, h), Image.Resampling.LANCZOS)
    out = Image.alpha_composite(out, rim)

    dst = ASSETS_DIR / "banner-framed.webp"
    out.save(dst, format="WEBP", quality=88, method=6)
    print(f"WEBP OK: {dst} ({w}x{h}, {dst.stat().st_size} bytes)")


def estimate_mono_width(text: str, font_size: float) -> float:
    total = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            total += font_size * 1.04
        elif ch == "·":
            total += font_size * 0.60
        else:
            total += font_size * 0.602
    return round(total, 1)


def estimate_sans_width(text: str, font_size: float) -> float:
    total = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            total += font_size * 1.02
        elif ch in "ilI1.,·: ":
            total += font_size * 0.36
        elif ch in "MW@#":
            total += font_size * 0.85
        elif ch.isupper():
            total += font_size * 0.66
        else:
            total += font_size * 0.56
    return round(total, 1)


def build_hero_svg(theme_key: str) -> str:
    t = THEMES[theme_key]
    g0, g1, g2 = t["hero_grad"]
    slot = 4.0
    total_sec = slot * len(PHRASES)
    font_size = 14.5
    term_cx = 398.0

    def kt(sec: float) -> str:
        return f"{sec / total_sec:.6f}"

    masks_xml = []
    items_xml = []
    for idx, phrase in enumerate(PHRASES):
        tw = estimate_mono_width(phrase, font_size)
        sx = round(term_cx - tw / 2.0, 1)
        mx = round(sx - 4.0, 1)
        mw = round(tw + 8.0, 1)

        s0 = idx * slot
        t_start = s0 + (0.01 if idx == 0 else 0.0)
        t_appear = s0 + 0.08
        t_typed = s0 + 2.15
        t_hold = s0 + 3.55
        t_end = s0 + 3.92

        masks_xml.append(
            f'    <mask id="hm{idx}">\n'
            f'      <rect x="{mx}" y="114" width="0" height="38" fill="#FFFFFF">\n'
            f'        <animate attributeName="width" dur="{int(total_sec)}s" repeatCount="indefinite"\n'
            f'                 values="0;0;{mw};{mw};0;0"\n'
            f'                 keyTimes="0;{kt(t_start)};{kt(t_typed)};{kt(t_hold)};{kt(t_end)};1"/>\n'
            f'      </rect>\n'
            f'    </mask>'
        )
        cx0 = round(sx - 1.0, 1)
        cdx = round(tw + 4.0, 1)
        items_xml.append(
            f'  <g class="t-item t-item-{idx}" opacity="0">\n'
            f'    <animate attributeName="opacity" dur="{int(total_sec)}s" repeatCount="indefinite"\n'
            f'             values="0;0;1;1;0;0"\n'
            f'             keyTimes="0;{kt(t_start)};{kt(t_appear)};{kt(t_hold)};{kt(t_end)};1"/>\n'
            f'    <text class="term-copy" x="{int(term_cx)}" y="138" font-size="{font_size}" mask="url(#hm{idx})">{escape(phrase)}</text>\n'
            f'    <rect class="term-cursor" x="{cx0}" y="123" width="2" height="20" rx="1">\n'
            f'      <animateTransform attributeName="transform" type="translate" dur="{int(total_sec)}s" repeatCount="indefinite"\n'
            f'                        values="0 0;0 0;{cdx} 0;{cdx} 0;0 0;0 0"\n'
            f'                        keyTimes="0;{kt(t_start)};{kt(t_typed)};{kt(t_hold)};{kt(t_end)};1"/>\n'
            f'      <animate attributeName="opacity" values="1;0;1" dur="0.8s" calcMode="discrete" repeatCount="indefinite"/>\n'
            f'    </rect>\n'
            f'  </g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="162" viewBox="0 0 760 162" role="img" aria-labelledby="hero-title hero-desc">
  <title id="hero-title">你好，我是白龙 — Agent Memory · Windows Tooling · Engineering Harness</title>
  <desc id="hero-desc">白龙的主页头图与十二句动态打字介绍。</desc>
  <defs>
    <linearGradient id="title-grad" x1="220" y1="0" x2="540" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{g0}"/>
      <stop offset="52%" stop-color="{g1}"/>
      <stop offset="100%" stop-color="{g2}"/>
    </linearGradient>
    <linearGradient id="wing-l" x1="210" y1="0" x2="345" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#72B8C4" stop-opacity="0"/>
      <stop offset="100%" stop-color="#72B8C4" stop-opacity="0.75"/>
    </linearGradient>
    <linearGradient id="wing-r" x1="415" y1="0" x2="550" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#72B8C4" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#72B8C4" stop-opacity="0"/>
    </linearGradient>
{chr(10).join(masks_xml)}
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .hero-name {{ font-size: 29px; font-weight: 800; fill: url(#title-grad); letter-spacing: 1.4px; text-anchor: middle; }}
    .hero-sub {{ font-size: 11px; font-weight: 700; fill: {t["subtitle"]}; letter-spacing: 1.5px; text-anchor: middle; }}
    .hero-motto {{ font-size: 13.2px; font-weight: 400; fill: {t["body"]}; text-anchor: middle; }}
    .term-copy {{
      fill: {t["term_text"]};
      font-family: "Cascadia Code", "JetBrains Mono", "SFMono-Regular", Consolas, "Microsoft YaHei", monospace;
      font-weight: 600;
      text-anchor: middle;
    }}
    .term-chevron {{
      fill: #72B8C4;
      font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace;
      font-size: 15px;
      font-weight: 700;
    }}
    .term-cursor {{ fill: {t["cursor"]}; }}
    @media (prefers-reduced-motion: reduce) {{
      .t-item {{ display: none; }}
      .t-item-0 {{ display: inline; opacity: 1 !important; }}
      .t-item-0 .term-copy {{ mask: none !important; }}
      .term-cursor {{ display: none; }}
    }}
  </style>

  <!-- Top Nachoneko paw & star ornament -->
  <line x1="210" y1="16" x2="344" y2="16" stroke="url(#wing-l)" stroke-width="1.3" stroke-linecap="round"/>
  <line x1="416" y1="16" x2="550" y2="16" stroke="url(#wing-r)" stroke-width="1.3" stroke-linecap="round"/>
  <g transform="translate(360, 16) scale(0.75)" fill="{t["star"]}">
    <path d="{STAR_PATH}">
      <animate attributeName="opacity" values="0.35;1;0.35" dur="3.4s" repeatCount="indefinite"/>
    </path>
  </g>
  <g transform="translate(380, 16) scale(0.55)" fill="{t["paw"]}">
    <ellipse cx="0" cy="4" rx="7.5" ry="5.5"/>
    <circle cx="-8" cy="-3.5" r="3"/>
    <circle cx="-2.6" cy="-7" r="3.1"/>
    <circle cx="3.1" cy="-6.8" r="3.1"/>
    <circle cx="8.2" cy="-3.2" r="2.9"/>
  </g>
  <g transform="translate(400, 16) scale(0.75)" fill="{t["star"]}">
    <path d="{STAR_PATH}">
      <animate attributeName="opacity" values="1;0.35;1" dur="3.4s" repeatCount="indefinite"/>
    </path>
  </g>

  <!-- Name, Domain & Motto -->
  <text x="380" y="54" class="hero-name">你好，我是白龙</text>
  <text x="380" y="77" class="hero-sub">AGENT MEMORY  ·  WINDOWS TOOLING  ·  ENGINEERING HARNESS</text>
  <text x="380" y="99" class="hero-motto">让 Agent 记得走过的路，也让工具安静地解决问题。</text>

  <!-- Frosted Terminal Typing Pill -->
  <rect x="96" y="114" width="568" height="38" rx="19" fill="{t["term_bg"]}" stroke="{t["term_border"]}" stroke-width="1.2"/>
  <circle cx="118" cy="133" r="3.6" fill="#72B8C4"/>
  <circle cx="131" cy="133" r="3.6" fill="#819CBF"/>
  <circle cx="144" cy="133" r="3.6" fill="#F2B8C6"/>
  <text x="160" y="138" class="term-chevron">›</text>
{chr(10).join(items_xml)}
</svg>
'''


def build_spotlight_svg(
    theme_key: str,
    title: str,
    badge: str,
    subtitle: str,
    accent: str,
    icon_bg_light: str,
    icon_bg_dark: str,
    icon_svg: str,
) -> str:
    t = THEMES[theme_key]
    icon_bg = icon_bg_light if theme_key == "light" else icon_bg_dark
    title_w = estimate_sans_width(title, 14.5)
    badge_x = 64 + title_w + 10
    badge_w = estimate_sans_width(badge, 9.5) + 14

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="375" height="62" viewBox="0 0 375 62" role="img" aria-label="{escape(title)} · {escape(subtitle)}">
  <defs>
    <linearGradient id="sp-bg" x1="0" y1="0" x2="375" y2="62" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["card_bg_1"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <radialGradient id="sp-glow" cx="15%" cy="30%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="sp-clip"><rect x="0.8" y="0.8" width="373.4" height="60.4" rx="14"/></clipPath>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .sp-title {{ font-size: 14.5px; font-weight: 700; fill: {t["title"]}; }}
    .sp-badge {{ font-size: 9.5px; font-weight: 700; fill: {t["chip_text"]}; letter-spacing: 0.4px; }}
    .sp-sub {{ font-size: 11.4px; fill: {t["body"]}; }}
  </style>
  <rect x="0.8" y="0.8" width="373.4" height="60.4" rx="14" fill="url(#sp-bg)" stroke="{t["card_border"]}" stroke-width="1.2"/>
  <rect x="0.8" y="0.8" width="373.4" height="60.4" rx="14" fill="url(#sp-glow)" clip-path="url(#sp-clip)"/>
  <rect x="1.2" y="13" width="3.2" height="36" rx="1.6" fill="{accent}"/>

  <rect x="15" y="13" width="36" height="36" rx="10" fill="{icon_bg}"/>
  <g transform="translate(23, 21)">{icon_svg}</g>

  <text x="64" y="28" class="sp-title">{escape(title)}</text>
  <rect x="{badge_x:.1f}" y="15.5" width="{badge_w:.1f}" height="16" rx="8" fill="{t["chip_bg"]}"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="26.5" class="sp-badge" text-anchor="middle">{escape(badge)}</text>
  <text x="64" y="46.5" class="sp-sub">{escape(subtitle)}</text>

  <circle cx="348" cy="31" r="12" fill="{t["arrow_bg"]}"/>
  <path d="M344.5 34.5 L351.5 27.5 M346 27.5 H351.5 V33" fill="none" stroke="{t["arrow_fg"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def build_social_pill_svg(theme_key: str, width: int, label: str, icon_color: str, icon_svg: str) -> str:
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="32" viewBox="0 0 {width} 32" role="img" aria-label="{escape(label)}">
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 12px; font-weight: 600; fill: {t["title"]}; }}
  </style>
  <rect x="0.8" y="0.8" width="{width - 1.6:.1f}" height="30.4" rx="15.2" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1.15"/>
  <g transform="translate(13, 9)" fill="{icon_color}" stroke="{icon_color}">{icon_svg}</g>
  <text x="34" y="20.2">{escape(label)}</text>
</svg>
'''


def build_section_header_svg(theme_key: str, num: str, title: str, line_x: int) -> str:
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="40" viewBox="0 0 760 40" role="img" aria-label="{escape(num)} {escape(title)}">
  <defs>
    <linearGradient id="sec-line" x1="{line_x}" y1="0" x2="738" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#72B8C4" stop-opacity="0.65"/>
      <stop offset="65%" stop-color="#536F9D" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#536F9D" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .sec-num {{ font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; font-size: 11px; font-weight: 700; fill: {t["chip_text"]}; }}
    .sec-title {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 16.5px; font-weight: 700; fill: {t["title"]}; }}
  </style>
  <rect x="1" y="8" width="32" height="24" rx="12" fill="{t["chip_bg"]}" stroke="{t["card_border"]}" stroke-width="1"/>
  <text x="17" y="24" class="sec-num" text-anchor="middle">{escape(num)}</text>
  <text x="44" y="25.5" class="sec-title">{escape(title)}</text>
  <line x1="{line_x}" y1="20" x2="736" y2="20" stroke="url(#sec-line)" stroke-width="1.4" stroke-linecap="round"/>
  <g transform="translate(748, 20) scale(0.75)" fill="{t["star"]}" opacity="0.8">
    <path d="{STAR_PATH}"/>
  </g>
</svg>
'''


def build_project_card_svg(theme_key: str, cfg: dict) -> str:
    t = THEMES[theme_key]
    icon_bg = cfg["icon_bg_light"] if theme_key == "light" else cfg["icon_bg_dark"]
    accent1, accent2 = cfg["accent_grad"]
    lang_color = cfg["lang_color_light"] if theme_key == "light" else cfg["lang_color_dark"]

    # Right-aligned rounded chips
    chips_xml = []
    right_cursor = 356.0
    for tag in reversed(cfg["tags"]):
        cw = estimate_sans_width(tag, 10.2) + 14.0
        cx = right_cursor - cw
        chips_xml.append(
            f'  <rect x="{cx:.1f}" y="124" width="{cw:.1f}" height="19" rx="9.5" fill="{t["chip_bg"]}"/>\n'
            f'  <text x="{cx + cw / 2:.1f}" y="136.8" class="chip" text-anchor="middle">{escape(tag)}</text>'
        )
        right_cursor = cx - 6.0

    paw = PAW_WATERMARK.format(x=332, y=102, rot=-18, s=1.35, color=t["paw"], op="0.06")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="375" height="156" viewBox="0 0 375 156" role="img" aria-labelledby="ct cd">
  <title id="ct">{escape(cfg["title"])} · {escape(cfg["subtitle"])}</title>
  <desc id="cd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="375" y2="156" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["card_bg_1"]}"/>
      <stop offset="100%" stop-color="{t["card_bg_2"]}"/>
    </linearGradient>
    <linearGradient id="cbar" x1="0" y1="0" x2="375" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent1}"/>
      <stop offset="100%" stop-color="{accent2}"/>
    </linearGradient>
    <radialGradient id="cglow" cx="88%" cy="14%" r="48%">
      <stop offset="0%" stop-color="{accent2}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{accent2}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cclip"><rect x="0.8" y="0.8" width="373.4" height="154.4" rx="15"/></clipPath>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .c-title {{ font-size: 15.5px; font-weight: 700; fill: {t["title"]}; }}
    .c-sub {{ font-size: 11px; font-weight: 500; fill: {t["subtitle"]}; }}
    .c-body {{ font-size: 11.8px; fill: {t["body"]}; }}
    .c-lang {{ font-size: 11.5px; font-weight: 600; fill: {t["title"]}; }}
    .chip {{ font-size: 10px; font-weight: 600; fill: {t["chip_text"]}; }}
  </style>

  <rect x="0.8" y="0.8" width="373.4" height="154.4" rx="15" fill="url(#cbg)" stroke="{t["card_border"]}" stroke-width="1.2"/>
  <rect x="0.8" y="0.8" width="373.4" height="154.4" rx="15" fill="url(#cglow)" clip-path="url(#cclip)"/>
  <rect x="0" y="0" width="375" height="3.5" fill="url(#cbar)" clip-path="url(#cclip)"/>
  {paw}

  <!-- Icon & Title -->
  <rect x="18" y="19" width="38" height="38" rx="11" fill="{icon_bg}"/>
  <g transform="translate(27, 28)">{cfg["icon"]}</g>
  <text x="67" y="34.5" class="c-title">{escape(cfg["title"])}</text>
  <text x="67" y="51" class="c-sub">{escape(cfg["subtitle"])}</text>

  <!-- Arrow -->
  <circle cx="345" cy="36" r="12" fill="{t["arrow_bg"]}"/>
  <path d="M341.5 39.5 L348.5 32.5 M343 32.5 H348.5 V38" fill="none" stroke="{t["arrow_fg"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Two-line description -->
  <text x="20" y="79" class="c-body">{escape(cfg["line1"])}</text>
  <text x="20" y="98" class="c-body">{escape(cfg["line2"])}</text>

  <!-- Divider & Footer -->
  <line x1="20" y1="113" x2="355" y2="113" stroke="{t["divider"]}" stroke-width="1"/>
  <circle cx="26" cy="133.5" r="4.2" fill="{lang_color}"/>
  <text x="36" y="137.5" class="c-lang">{escape(cfg["lang"])}</text>
{chr(10).join(chips_xml)}
</svg>
'''


def build_footer_svg(theme_key: str) -> str:
    t = THEMES[theme_key]
    g0, g1, g2 = t["hero_grad"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="106" viewBox="0 0 760 106" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <defs>
    <linearGradient id="f-grad" x1="240" y1="0" x2="520" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{g0}"/>
      <stop offset="52%" stop-color="{g1}"/>
      <stop offset="100%" stop-color="{g2}"/>
    </linearGradient>
    <clipPath id="f-clip"><rect x="0" y="0" width="760" height="106" rx="16"/></clipPath>
  </defs>
  <style>
    .f-note {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 12px; fill: {t["subtitle"]}; text-anchor: middle; }}
    .f-main {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 18px; font-weight: 700; fill: url(#f-grad); letter-spacing: 1px; text-anchor: middle; }}
  </style>

  <g clip-path="url(#f-clip)">
    <!-- Soft layered ocean-ice waves -->
    <path d="M0 78 Q 190 54 380 76 T 760 72 L 760 106 L 0 106 Z" fill="{t["wave1"]}" opacity="0.14"/>
    <path d="M0 86 Q 170 68 360 86 T 760 82 L 760 106 L 0 106 Z" fill="{t["wave2"]}" opacity="0.14"/>
    <path d="M0 94 Q 210 82 400 94 T 760 90 L 760 106 L 0 106 Z" fill="{t["wave3"]}" opacity="0.16"/>

    <!-- Minimalist peeking Nachoneko cat ears & twinkling stars -->
    <g transform="translate(380, 18)" fill="none" stroke="{t["paw"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
      <path d="M-16 6 L-11 -4 L-4 2 Q0 0 4 2 L11 -4 L16 6"/>
      <circle cx="-5.5" cy="6.5" r="1.1" fill="{t["paw"]}" stroke="none"/>
      <circle cx="5.5" cy="6.5" r="1.1" fill="{t["paw"]}" stroke="none"/>
      <path d="M-2.5 8.5 Q0 10.5 2.5 8.5" stroke-width="1.2"/>
    </g>

    <g transform="translate(215, 34) scale(0.65)" fill="{t["star"]}">
      <path d="{STAR_PATH}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.8s" repeatCount="indefinite"/></path>
    </g>
    <g transform="translate(545, 34) scale(0.65)" fill="{t["star"]}">
      <path d="{STAR_PATH}"><animate attributeName="opacity" values="0.95;0.3;0.95" dur="3.8s" repeatCount="indefinite"/></path>
    </g>
    <g transform="translate(150, 62) scale(0.45)" fill="#F2B8C6">
      <path d="{STAR_PATH}"><animate attributeName="opacity" values="0.25;0.85;0.25" dur="4.4s" repeatCount="indefinite"/></path>
    </g>
    <g transform="translate(610, 60) scale(0.45)" fill="#F2B8C6">
      <path d="{STAR_PATH}"><animate attributeName="opacity" values="0.85;0.25;0.85" dur="4.4s" repeatCount="indefinite"/></path>
    </g>

    <text x="380" y="47" class="f-note">谢谢你路过这间小小的代码房间 ♡</text>
    <text x="380" y="75" class="f-main">またね，下一段记忆见</text>
  </g>
</svg>
'''


ICON_MEMORY = (
    '<circle cx="4.5" cy="5" r="2.6" fill="#2F7F90"/>'
    '<circle cx="15.5" cy="4.5" r="2.2" fill="#72B8C4"/>'
    '<circle cx="10" cy="15" r="2.8" fill="#536F9D"/>'
    '<path d="M6.8 6.4 L13.4 5 M6 7.4 L9 12.6 M14.4 6.6 L11.4 12.6" stroke="#72B8C4" stroke-width="1.5" stroke-linecap="round"/>'
)

ICON_SHIELD = (
    '<path d="M10 1.5 L17 4.2 V9.6 C17 14 14 17.2 10 18.8 C6 17.2 3 14 3 9.6 V4.2 Z" '
    'fill="none" stroke="#536F9D" stroke-width="1.7" stroke-linejoin="round"/>'
    '<rect x="7.3" y="9.2" width="5.4" height="4.4" rx="1.2" fill="#72B8C4"/>'
    '<path d="M8.5 9.2 V7.6 A1.5 1.5 0 0 1 11.5 7.6 V9.2" fill="none" stroke="#536F9D" stroke-width="1.5"/>'
)

ICON_HARNESS = (
    '<rect x="2" y="3" width="6.5" height="5.5" rx="1.6" fill="none" stroke="#4C78A8" stroke-width="1.6"/>'
    '<rect x="11.5" y="11.5" width="6.5" height="5.5" rx="1.6" fill="none" stroke="#72B8C4" stroke-width="1.6"/>'
    '<circle cx="14.7" cy="5.7" r="2.6" fill="#72B8C4"/>'
    '<path d="M8.5 5.7 H12 M5.2 8.5 V14.2 H11.5" fill="none" stroke="#536F9D" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_PRISM = (
    '<path d="M10 2 L17.2 6 V14 L10 18 L2.8 14 V6 Z" fill="none" stroke="#6B8CAE" stroke-width="1.6" stroke-linejoin="round"/>'
    '<path d="M10 2 V10 M10 10 L17.2 6 M10 10 L2.8 6 M10 10 V18" fill="none" stroke="#72B8C4" stroke-width="1.3" stroke-linecap="round"/>'
    '<circle cx="10" cy="10" r="2.2" fill="#F2B8C6"/>'
)

ICON_BLOG = (
    '<circle cx="7" cy="7" r="5.5" fill="none" stroke-width="1.4"/>'
    '<ellipse cx="7" cy="7" rx="2.6" ry="5.5" fill="none" stroke-width="1.2"/>'
    '<line x1="1.8" y1="7" x2="12.2" y2="7" stroke-width="1.2"/>'
)

ICON_X = (
    '<path d="M8.2 5.9 L12.8 1 H11.6 L7.6 5.3 L4.4 1 H0.8 L5.6 7.7 L0.8 13 H2 L6.2 8.4 L9.6 13 H13.2 Z" stroke="none"/>'
)

ICON_MAIL = (
    '<rect x="1.2" y="2.5" width="11.6" height="9" rx="1.8" fill="none" stroke-width="1.4"/>'
    '<path d="M2 3.4 L7 7.6 L12 3.4" fill="none" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
)

PROJECT_CARDS = [
    {
        "slug": "erii",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎 · Agent Memory",
        "line1": "解耦、零依赖的 LLM Agent 长期记忆引擎，",
        "line2": "覆盖经验回想与印象整合，让任务复用过往经验。",
        "lang": "Python",
        "lang_color_light": "#2F7F90",
        "lang_color_dark": "#4FB3C6",
        "accent_grad": ("#2F7F90", "#72B8C4"),
        "icon_bg_light": "#E3F3F7",
        "icon_bg_dark": "#162A36",
        "icon": ICON_MEMORY,
        "tags": ["Agent Memory", "RAG", "Zero-Dep"],
    },
    {
        "slug": "updatelock",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫 · Native ACL",
        "line1": "基于原生 Win32 API 与 NTFS ACL 的权限锁死工具，",
        "line2": "安静暂停或恢复微信等软件自动更新，清晰可逆。",
        "lang": "C++",
        "lang_color_light": "#536F9D",
        "lang_color_dark": "#819CBF",
        "accent_grad": ("#536F9D", "#819CBF"),
        "icon_bg_light": "#E7EFF8",
        "icon_bg_dark": "#192638",
        "icon": ICON_SHIELD,
        "tags": ["Win32 API", "NTFS ACL", "PowerShell"],
    },
    {
        "slug": "dsh",
        "title": "DeepSeek Harness",
        "subtitle": "工程任务编排 & 仓库安全门禁双插件",
        "line1": "面向 AI 研发流程的控制面双插件：支持 /mission",
        "line2": "任务编排发布门禁，以及 /security 策略评估裁决。",
        "lang": "TypeScript",
        "lang_color_light": "#4C78A8",
        "lang_color_dark": "#6BA3D6",
        "accent_grad": ("#4C78A8", "#72B8C4"),
        "icon_bg_light": "#E5F0F9",
        "icon_bg_dark": "#18293C",
        "icon": ICON_HARNESS,
        "tags": ["Control Plane", "Security"],
    },
    {
        "slug": "kipfel",
        "title": "Kipfel Wardrobe",
        "subtitle": "L4D2 创意工坊装扮管理工具",
        "line1": "Left 4 Dead 2 Kipfel 模组桌面端装扮工坊工具，",
        "line2": "支持实时 3D 预览、配饰开关、染色、夜光与恢复。",
        "lang": "Python",
        "lang_color_light": "#2F7F90",
        "lang_color_dark": "#4FB3C6",
        "accent_grad": ("#6B8CAE", "#F2B8C6"),
        "icon_bg_light": "#EDF1F8",
        "icon_bg_dark": "#1D2739",
        "icon": ICON_PRISM,
        "tags": ["JavaScript", "3D Preview", "Mod"],
    },
]


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_framed_banner()

    for theme in ("light", "dark"):
        write_svg(ASSETS_DIR / f"hero-{theme}.svg", build_hero_svg(theme))
        write_svg(
            ASSETS_DIR / f"spot-erii-{theme}.svg",
            build_spotlight_svg(
                theme,
                "E.R.I.I",
                "FLAGSHIP",
                "让 Agent 在后续任务中找回过去的经验",
                "#2F7F90",
                "#E3F3F7",
                "#162A36",
                ICON_MEMORY,
            ),
        )
        write_svg(
            ASSETS_DIR / f"spot-updatelock-{theme}.svg",
            build_spotlight_svg(
                theme,
                "UpdateLock",
                "WINDOWS",
                "安静暂停或恢复微信等软件的自动更新",
                "#536F9D",
                "#E7EFF8",
                "#192638",
                ICON_SHIELD,
            ),
        )
        write_svg(
            ASSETS_DIR / f"pill-blog-{theme}.svg",
            build_social_pill_svg(theme, 136, "Blog · 白龙.cn", "#2F7F90" if theme == "light" else "#72B8C4", ICON_BLOG),
        )
        write_svg(
            ASSETS_DIR / f"pill-x-{theme}.svg",
            build_social_pill_svg(theme, 168, "X · @Hakuryubailong", "#536F9D" if theme == "light" else "#9BB6DF", ICON_X),
        )
        write_svg(
            ASSETS_DIR / f"pill-mail-{theme}.svg",
            build_social_pill_svg(theme, 138, "Mail · Say Hello", "#4C78A8" if theme == "light" else "#85CAD7", ICON_MAIL),
        )

        for slug, num, title, lx in (
            ("about", "01", "About me · 关于我", 214),
            ("works", "02", "Selected Works · 正在做的事", 292),
            ("toolbox", "03", "Toolbox · 工具箱", 204),
            ("footprint", "04", "Footprint · 足迹", 204),
        ):
            write_svg(ASSETS_DIR / f"sec-{slug}-{theme}.svg", build_section_header_svg(theme, num, title, lx))

        for cfg in PROJECT_CARDS:
            write_svg(ASSETS_DIR / f"card-{cfg['slug']}-{theme}.svg", build_project_card_svg(theme, cfg))

        write_svg(ASSETS_DIR / f"footer-{theme}.svg", build_footer_svg(theme))


if __name__ == "__main__":
    main()
