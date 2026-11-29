#!/usr/bin/env python3
"""Build quiet, editorial 'Ice-Blue Sketchbook' assets for bailong-Hakuryu's GitHub profile.

Design rules:
- Palette sampled directly from assets/banner.jpg (Sunlit Aqua #67B7C9, Deep Ocean Ink #26657A,
  Slate Mist #4F6D8E, Silver Fur #8D9AA8).
- Restraint over decoration: whisper-thin borders, generous padding, zero SaaS badges/arrows/glows.
- Desktop + Mobile 1:1 legibility: every SVG with body text is <= 360px wide so phones (~360-390px)
  render them at ~97-100% native scale with zero microscopic text and zero horizontal overflow.
"""

from __future__ import annotations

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
        "surface": "#FAFDFE",
        "border": "#DCE8EE",
        "title": "#1C2E3D",
        "body": "#3D556A",
        "muted": "#6E8599",
        "whisper": "#4A6B80",
        "wordmark_a": "#215B6E",
        "wordmark_b": "#4F6D8E",
        "accent": "#67B7C9",
        "accent_deep": "#26657A",
        "slate": "#4F6D8E",
        "hairline": "#8EB4C4",
        "cat_stroke": "#7E9CAE",
    },
    "dark": {
        "surface": "#111822",
        "border": "#212F40",
        "title": "#E8F1F7",
        "body": "#B4C6D6",
        "muted": "#7C93A8",
        "whisper": "#9AC2D2",
        "wordmark_a": "#ECF6F9",
        "wordmark_b": "#97D2E0",
        "accent": "#76C2D3",
        "accent_deep": "#67B7C9",
        "slate": "#89A6C4",
        "hairline": "#5A8B9D",
        "cat_stroke": "#7BA0B3",
    },
}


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
    radius = 20 * scale

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    mask = mask.resize((w, h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    # Whisper-thin 1px sunlit inner edge
    rim = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle(
        (2, 2, sw - 3, sh - 3),
        radius=radius - 2,
        outline=(210, 240, 248, 110),
        width=4,
    )
    rim = rim.resize((w, h), Image.Resampling.LANCZOS)
    out = Image.alpha_composite(out, rim)

    dst = ASSETS_DIR / "banner-framed.webp"
    out.save(dst, format="WEBP", quality=88, method=6)
    print(f"WEBP OK: {dst} ({w}x{h}, {dst.stat().st_size} bytes)")


def build_wordmark_svg(theme_key: str) -> str:
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="280" height="44" viewBox="0 0 280 44" role="img" aria-label="白龙 Hakuryu">
  <defs>
    <linearGradient id="wm-grad" x1="40" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["wordmark_a"]}"/>
      <stop offset="100%" stop-color="{t["wordmark_b"]}"/>
    </linearGradient>
  </defs>
  <style>
    .cn {{
      font-family: "Songti SC", "Noto Serif SC", "STSong", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 26px;
      font-weight: 700;
      letter-spacing: 3px;
      fill: url(#wm-grad);
    }}
    .en {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", sans-serif;
      font-size: 13.5px;
      font-weight: 400;
      letter-spacing: 2.2px;
      fill: {t["muted"]};
    }}
  </style>
  <text x="116" y="31" class="cn" text-anchor="end">白龙</text>
  <line x1="130" y1="13" x2="130" y2="31" stroke="{t["hairline"]}" stroke-width="1" opacity="0.55"/>
  <text x="144" y="27.5" class="en" text-anchor="start">Hakuryu</text>
  <path d="M236,15 C236.5,17.2 237.3,18 239.5,18.5 C237.3,19 236.5,19.8 236,22 C235.5,19.8 234.7,19 232.5,18.5 C234.7,18 235.5,17.2 236,15 Z"
        fill="{t["accent"]}" opacity="0.85"/>
</svg>
'''


def build_whisper_svg(theme_key: str) -> str:
    """Borderless, gentle crossfading subtitle — quiet like a Japanese film caption."""
    t = THEMES[theme_key]
    slot = 5.5
    total = slot * len(WHISPERS)

    def kt(sec: float) -> str:
        return f"{sec / total:.6f}"

    lines_xml = []
    for idx, text in enumerate(WHISPERS):
        if idx == 0:
            # Start immediately visible at t=0 so first-paint is never blank/faded
            t_hold = 4.35
            t_out = 5.25
            t_back = total - 0.85
            lines_xml.append(
                f'  <text x="200" y="18.5" class="line line-0" opacity="1">{escape(text)}'
                f'<animate attributeName="opacity" dur="{total:.1f}s" repeatCount="indefinite" '
                f'values="1;1;0;0;1" keyTimes="0;{kt(t_hold)};{kt(t_out)};{kt(t_back)};1"/>'
                f'</text>'
            )
        else:
            s0 = idx * slot
            t_in = s0 + 0.85
            t_hold = s0 + 4.35
            t_out = s0 + 5.25
            lines_xml.append(
                f'  <text x="200" y="18.5" class="line line-{idx}" opacity="0">{escape(text)}'
                f'<animate attributeName="opacity" dur="{total:.1f}s" repeatCount="indefinite" '
                f'values="0;0;1;1;0;0" keyTimes="0;{kt(s0)};{kt(t_in)};{kt(t_hold)};{kt(t_out)};1"/>'
                f'</text>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="26" viewBox="0 0 400 26" role="img" aria-label="关于记忆、工具与猫的短句">
  <style>
    .line {{
      font-family: "Cascadia Code", "JetBrains Mono", "SFMono-Regular", Consolas, "PingFang SC", "Microsoft YaHei", monospace;
      font-size: 12.2px;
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


def build_divider_svg(theme_key: str) -> str:
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="16" viewBox="0 0 480 16" role="presentation" aria-hidden="true">
  <defs>
    <linearGradient id="div-l" x1="20" y1="0" x2="226" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["hairline"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["hairline"]}" stop-opacity="0.48"/>
    </linearGradient>
    <linearGradient id="div-r" x1="254" y1="0" x2="460" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["hairline"]}" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="{t["hairline"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="20" y1="8" x2="226" y2="8" stroke="url(#div-l)" stroke-width="1"/>
  <path d="M240,4.2 L243.2,8 L240,11.8 L236.8,8 Z" fill="none" stroke="{t["accent"]}" stroke-width="1" opacity="0.7"/>
  <line x1="254" y1="8" x2="460" y2="8" stroke="url(#div-r)" stroke-width="1"/>
</svg>
'''


def build_work_card_svg(theme_key: str, cfg: dict) -> str:
    """Quiet 360x124 gallery card — generous whitespace, whisper-thin border, 1:1 mobile legibility."""
    t = THEMES[theme_key]
    lang_dot = t["accent_deep"] if cfg["slug"] == "erii" else t["slate"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="124" viewBox="0 0 360 124" role="img" aria-labelledby="wt wd">
  <title id="wt">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="wd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .w-title {{ font-size: 15.5px; font-weight: 700; fill: {t["title"]}; }}
    .w-lang {{ font-size: 11.5px; font-weight: 500; fill: {t["muted"]}; }}
    .w-body {{ font-size: 12.2px; font-weight: 400; fill: {t["body"]}; }}
    .w-meta {{
      font-family: "Cascadia Code", "SFMono-Regular", Consolas, sans-serif;
      font-size: 10.5px;
      fill: {t["muted"]};
    }}
  </style>

  <rect x="0.6" y="0.6" width="358.8" height="122.8" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>

  <!-- Subtle minimal 14px line mark + Title + Language -->
  <g transform="translate(22, 20)" stroke="{lang_dot}" fill="none" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"]}
  </g>
  <text x="44" y="32" class="w-title">{escape(cfg["title"])}</text>
  <circle cx="{cfg["dot_x"]}" cy="27.5" r="3.2" fill="{lang_dot}"/>
  <text x="338" y="31.5" class="w-lang" text-anchor="end">{escape(cfg["lang"])}</text>

  <!-- Two airy description lines -->
  <text x="22" y="60" class="w-body">{escape(cfg["line1"])}</text>
  <text x="22" y="80" class="w-body">{escape(cfg["line2"])}</text>

  <!-- Quiet bottom metadata (no pill borders) -->
  <text x="22" y="105" class="w-meta">{escape(cfg["meta"])}</text>
</svg>
'''


def build_signoff_svg(theme_key: str) -> str:
    """Minimalist 1-stroke cat ears + quiet farewell — 280px wide so 1:1 on mobile."""
    t = THEMES[theme_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="280" height="72" viewBox="0 0 280 72" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <defs>
    <linearGradient id="so-grad" x1="60" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["wordmark_a"]}"/>
      <stop offset="100%" stop-color="{t["wordmark_b"]}"/>
    </linearGradient>
  </defs>
  <style>
    .so-note {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 11.5px;
      fill: {t["muted"]};
      text-anchor: middle;
    }}
    .so-main {{
      font-family: "Songti SC", "Noto Serif SC", "PingFang SC", "Microsoft YaHei", serif;
      font-size: 15.5px;
      font-weight: 600;
      letter-spacing: 1px;
      fill: url(#so-grad);
      text-anchor: middle;
    }}
  </style>

  <!-- Minimalist single-stroke peeking cat silhouette -->
  <g transform="translate(140, 15)" fill="none" stroke="{t["cat_stroke"]}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
    <path d="M-15 6 L-10 -3.5 L-3.5 2 Q0 0.5 3.5 2 L10 -3.5 L15 6"/>
    <circle cx="-4.8" cy="6.5" r="0.9" fill="{t["cat_stroke"]}" stroke="none"/>
    <circle cx="4.8" cy="6.5" r="0.9" fill="{t["cat_stroke"]}" stroke="none"/>
    <path d="M-2.2 8.4 Q0 10 2.2 8.4" stroke-width="1.1"/>
  </g>

  <text x="140" y="42" class="so-note">谢谢你路过这间小小的代码房间 ♡</text>
  <text x="140" y="64" class="so-main">またね，下一段记忆见</text>
</svg>
'''


SIGNATURE_WORKS = [
    {
        "slug": "erii",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎",
        "lang": "Python",
        "dot_x": 292,
        "line1": "双轨长期记忆引擎，覆盖经验回想与印象整合，",
        "line2": "让 LLM Agent 在后续任务中复用过去的经验。",
        "meta": "Agent Memory  ·  RAG  ·  Zero-Dependency",
        "icon": (
            '<circle cx="3" cy="3.5" r="1.8"/>'
            '<circle cx="11.5" cy="3" r="1.6"/>'
            '<circle cx="7" cy="11.5" r="2"/>'
            '<path d="M4.8 3.4 L9.9 3.1 M4 5.2 L6.1 9.6 M10.6 4.6 L8.1 9.7"/>'
        ),
    },
    {
        "slug": "updatelock",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫",
        "lang": "C++",
        "dot_x": 304,
        "line1": "基于原生 Win32 API 与 NTFS ACL 的更新守卫，",
        "line2": "安静暂停或恢复微信等软件的自动更新。",
        "meta": "Win32 API  ·  NTFS ACL  ·  PowerShell",
        "icon": (
            '<path d="M7 1 L12.2 3.1 V7.2 C12.2 10.4 10 12.8 7 14 C4 12.8 1.8 10.4 1.8 7.2 V3.1 Z"/>'
            '<path d="M5.2 7.5 L6.5 8.8 L9.1 6.1"/>'
        ),
    },
]


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_framed_banner()

    for theme in ("light", "dark"):
        write_svg(ASSETS_DIR / f"wordmark-{theme}.svg", build_wordmark_svg(theme))
        write_svg(ASSETS_DIR / f"whisper-{theme}.svg", build_whisper_svg(theme))
        write_svg(ASSETS_DIR / f"divider-{theme}.svg", build_divider_svg(theme))
        for work in SIGNATURE_WORKS:
            write_svg(
                ASSETS_DIR / f"work-{work['slug']}-{theme}.svg",
                build_work_card_svg(theme, work),
            )
        write_svg(ASSETS_DIR / f"signoff-{theme}.svg", build_signoff_svg(theme))


if __name__ == "__main__":
    main()
