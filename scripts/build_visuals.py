#!/usr/bin/env python3
"""Build 'Nacho Sky Atelier — Monograph & Acrylic Edition' visual assets.

Materiality & Art Direction:
- Material A (Cotton-Vellum / Anodized Obsidian Slate): 5-layer physical SVG sandwich — dual-stage
  Gaussian contact+ambient shadow, 11-o'clock directional surface gradient, backlit radial accent bloom
  + 14px micro-dot print grid, directional gradient outer rim + 1px inner specular bevel + top glint.
- Material B (Museum Acrylic Photo Plates): 2x Retina Pillow+NumPy optical backdrop-blur frosted glass,
  1.6-2.0% photographic print grain, and Day Atelier vs. 3 AM Moonlit Studio color grading preserving
  Nachoneko's crystal cyan eyes.
- Material C (Translucent Enamel Acrylic Keycaps): SNS buttons with curved inner glass bevels and
  translucent cyan caustic shadows.
- Material D (Frosted Telemetry Slot): Recessed status channel preserving the 12-phrase stepped SMIL
  typewriter with zero glyph clipping and 1:1 mobile legibility.
"""

from __future__ import annotations

import base64
from html import escape
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, features

ASSETS_DIR = Path("assets")
ART_DIR = Path(__file__).resolve().parent / "art_sources"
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
        "surf_top": "#FFFFFF",
        "surf_mid": "#FBFDFF",
        "surf_bot": "#F0F8FD",
        "rim_top": "#CEE6F5",
        "rim_mid": "#D7EBF6",
        "rim_bot": "#DFEEF7",
        "lip_color": "#FFFFFF",
        "lip_op0": "0.96",
        "lip_op1": "0.28",
        "sh_contact": "#1E3A5F",
        "sh_contact_op": "0.06",
        "sh_amb": "#268AC0",
        "sh_amb_op": "0.095",
        "dot_color": "#1E4B6E",
        "dot_op": "0.055",
        "well_top": "#E5F3FB",
        "well_bot": "#FFFFFF",
        "well_rim": "#CBE4F4",
        "slot_top": "#E8F4FB",
        "slot_bot": "#F9FDFF",
        "slot_border": "#C9E5F5",
        "wm_top": "#CBE9FA",
        "wm_bot": "#E8F6FE",
        "divider": "#E1F0F8",
        "ink": "#1E2F40",
        "ink_shadow": "#C3E7F9",
        "body": "#3A5267",
        "muted": "#6B849A",
        "cyan": "#1CB4E6",
        "cyan_deep": "#0E8AB8",
        "cyan_soft": "#E5F6FE",
        "mint": "#1AB6A0",
        "mint_deep": "#0C8675",
        "mint_soft": "#E2FAF5",
        "peri": "#4D88F0",
        "peri_deep": "#3464C4",
        "peri_soft": "#E9F1FF",
        "blush": "#C87AE0",
        "blush_deep": "#9B52B5",
        "blush_soft": "#F6ECFD",
        "sakura": "#E882A8",
        "cat_top": "#2A3646",
        "cat_bot": "#171F2A",
        "cat_rim": "#3F5166",
        "whisper": "#345C74",
    },
    "dark": {
        "surf_top": "#192537",
        "surf_mid": "#121C2B",
        "surf_bot": "#0D1420",
        "rim_top": "#406187",
        "rim_mid": "#253850",
        "rim_bot": "#162334",
        "lip_color": "#9CE2FF",
        "lip_op0": "0.26",
        "lip_op1": "0.07",
        "sh_contact": "#010409",
        "sh_contact_op": "0.52",
        "sh_amb": "#02060C",
        "sh_amb_op": "0.64",
        "dot_color": "#8FD8FA",
        "dot_op": "0.05",
        "well_top": "#0B121D",
        "well_bot": "#172538",
        "well_rim": "#2A435F",
        "slot_top": "#0B131F",
        "slot_bot": "#132133",
        "slot_border": "#26405C",
        "wm_top": "#2B4463",
        "wm_bot": "#162538",
        "divider": "#1D3147",
        "ink": "#F0F8FC",
        "ink_shadow": "#0F405A",
        "body": "#C0D3E2",
        "muted": "#829DB5",
        "cyan": "#38C8F2",
        "cyan_deep": "#7EE1FC",
        "cyan_soft": "#122E44",
        "mint": "#38DFC6",
        "mint_deep": "#7EF0DF",
        "mint_soft": "#0F2E2F",
        "peri": "#73A5FF",
        "peri_deep": "#A8C7FF",
        "peri_soft": "#162745",
        "blush": "#D396F2",
        "blush_deep": "#E7C0FA",
        "blush_soft": "#281C38",
        "sakura": "#F49EC0",
        "cat_top": "#273549",
        "cat_bot": "#151D29",
        "cat_rim": "#547799",
        "whisper": "#9BD6EA",
    },
}

SPARKLE = "M0,-5.5 C0.6,-1.8 1.8,-0.6 5.5,0 C1.8,0.6 0.6,1.8 0,5.5 C-0.6,1.8 -1.8,0.6 -5.5,0 C-1.8,-0.6 -0.6,-1.8 0,-5.5 Z"
HEART = "M2.4,-1.0 C2.4,-2.4 0.6,-2.9 0,-1.7 C-0.6,-2.9 -2.4,-2.4 -2.4,-1.0 C-2.4,0.6 0,2.2 0,2.2 C0,2.2 2.4,0.6 2.4,-1.0 Z"


def write_svg(path: Path, content: str) -> None:
    ET.fromstring(content)
    path.write_text(content, encoding="utf-8")
    print(f"SVG OK: {path} ({len(content)} bytes)")


def add_film_grain(rgb: Image.Image, sigma: float = 2.6, seed: int = 42) -> Image.Image:
    """Subtle monochromatic photographic print grain for tactile luxury."""
    arr = np.asarray(rgb, dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8), mode="RGB")


def grade_night_studio(rgb: Image.Image, strength: float = 0.80, vignette: float = 0.24) -> Image.Image:
    """3 AM moonlit obsidian studio grade: dims pale glare into cool indigo while keeping cyan eyes luminous."""
    arr = np.asarray(rgb, dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = np.where(maxc > 1e-5, (maxc - minc) / (maxc + 1e-5), 0.0)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    cyan_glow = np.clip((b - r * 0.72) * 2.2, 0.0, 1.0) * np.clip(sat * 2.4, 0.0, 1.0)
    vivid = np.clip(sat * 1.9, 0.0, 1.0)
    keep = np.clip(np.maximum(cyan_glow * 1.15, vivid * 0.65), 0.0, 0.92)

    darken = 1.0 - (0.34 * strength) * (1.0 - keep * 0.78)
    nr = r * darken * (1.0 - 0.12 * strength * (1.0 - keep)) + cyan_glow * 0.02 * strength
    ng = g * darken * (1.0 - 0.04 * strength * (1.0 - keep)) + cyan_glow * 0.07 * strength
    nb = b * darken * (1.0 + 0.07 * strength * (1.0 - keep)) + cyan_glow * 0.09 * strength

    pale_sky = np.clip((lum - 0.72) * 2.8, 0.0, 1.0) * np.clip(1.0 - sat * 1.6, 0.0, 1.0)
    nr = nr * (1.0 - 0.30 * strength * pale_sky) + 0.075 * strength * pale_sky
    ng = ng * (1.0 - 0.24 * strength * pale_sky) + 0.125 * strength * pale_sky
    nb = nb * (1.0 - 0.14 * strength * pale_sky) + 0.205 * strength * pale_sky
    out = np.stack([nr, ng, nb], axis=-1)

    if vignette > 0:
        h, w = lum.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / max(w - 1, 1) - 0.5) * 2.0
        ny = (yy / max(h - 1, 1) - 0.44) * 2.0
        dist = np.sqrt(nx * nx + ny * ny)
        vig = 1.0 - vignette * np.clip((dist - 0.58) / 0.85, 0.0, 1.0) ** 1.7
        out = out * vig[..., None] + np.array([0.051, 0.067, 0.090], dtype=np.float32) * (1.0 - vig[..., None])

    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def build_dual_banners() -> None:
    """Build Day Atelier & 3 AM Moonlit Studio transparent acrylic-framed WebP hero banners."""
    src_path = ASSETS_DIR / "banner.jpg"
    if not src_path.exists():
        raise FileNotFoundError(src_path)
    if not features.check("webp"):
        raise RuntimeError("Pillow WebP encoder unavailable")

    raw = Image.open(src_path).convert("RGB")
    w, h = raw.size  # 1200 x 480
    pad_x, pad_top, pad_bot = 28, 12, 34
    cw, ch = w + pad_x * 2, h + pad_top + pad_bot

    # 4x supersampled rounded mask
    sc = 4
    sw, sh = w * sc, h * sc
    rad = 26 * sc
    rmask_hi = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(rmask_hi).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=rad, fill=255)
    rmask = rmask_hi.resize((w, h), Image.Resampling.LANCZOS)

    configs = [
        ("light", add_film_grain(ImageEnhance.Brightness(raw).enhance(1.04), sigma=2.0, seed=11), (26, 98, 138, 42), (24, 58, 92, 26), (112, 212, 246, 175), (255, 255, 255, 170)),
        ("dark", add_film_grain(grade_night_studio(raw, strength=0.76, vignette=0.28), sigma=2.5, seed=29), (2, 6, 12, 165), (1, 4, 9, 135), (82, 168, 212, 120), (156, 232, 255, 95)),
    ]

    for mode, graded, amb_col, con_col, outer_col, inner_col in configs:
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

        # Ambient + contact soft shadow
        sh_amb = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_amb.paste(Image.new("RGBA", (w, h), amb_col), (pad_x, pad_top + 12), rmask)
        sh_amb = sh_amb.filter(ImageFilter.GaussianBlur(radius=15))
        canvas = Image.alpha_composite(canvas, sh_amb)

        sh_con = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_con.paste(Image.new("RGBA", (w, h), con_col), (pad_x, pad_top + 3), rmask)
        sh_con = sh_con.filter(ImageFilter.GaussianBlur(radius=3.5))
        canvas = Image.alpha_composite(canvas, sh_con)

        # Framed plate
        plate = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        plate.paste(graded.convert("RGBA"), (0, 0), rmask)

        # Dual-layer specular acrylic glass rim (brighter along top edge)
        rim_hi = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rim_hi)
        rd.rounded_rectangle((2, 2, sw - 3, sh - 3), radius=rad - 2, outline=outer_col, width=5)
        rd.rounded_rectangle((8, 8, sw - 9, sh - 9), radius=rad - 8, outline=inner_col, width=3)
        # Subtle top specular catchlight glint
        rd.line((rad, 11, sw - rad, 11), fill=(255, 255, 255, 195 if mode == "light" else 135), width=4)
        rim = rim_hi.resize((w, h), Image.Resampling.LANCZOS)
        plate = Image.alpha_composite(plate, rim)

        canvas.alpha_composite(plate, (pad_x, pad_top))
        dst = ASSETS_DIR / f"banner-{mode}.webp"
        canvas.save(dst, format="WEBP", quality=89, method=6)
        print(f"WEBP OK: {dst} ({cw}x{ch}, {dst.stat().st_size} bytes)")


def build_nacho_art_plate_uri(theme_key: str) -> str:
    """Build 2x Retina (672x580) acrylic photo plate with real Gaussian-blurred frosted glass bio sheet & top pill."""
    is_dark = theme_key == "dark"
    src_file = ART_DIR / ("nacho-night-plate.png" if is_dark else "nacho-day-plate.png")
    base = Image.open(src_file).convert("RGB")

    if is_dark:
        base = add_film_grain(grade_night_studio(base, strength=0.86, vignette=0.22), sigma=2.8, seed=73)
    else:
        base = add_film_grain(ImageEnhance.Brightness(base).enhance(1.03), sigma=2.2, seed=37)

    comp = base.convert("RGBA")
    blurred = base.filter(ImageFilter.GaussianBlur(radius=20)).convert("RGBA")

    def apply_frosted_box(box: tuple[int, int, int, int], radius: int, tint: tuple[int, int, int, int], rim_col: tuple[int, int, int, int], top_glint: tuple[int, int, int, int]) -> None:
        nonlocal comp
        x0, y0, x1, y1 = box
        bw, bh = x1 - x0, y1 - y0
        m_hi = Image.new("L", (bw * 4, bh * 4), 0)
        ImageDraw.Draw(m_hi).rounded_rectangle((0, 0, bw * 4 - 1, bh * 4 - 1), radius=radius * 4, fill=255)
        mask = m_hi.resize((bw, bh), Image.Resampling.LANCZOS)

        patch = blurred.crop(box)
        tint_layer = Image.new("RGBA", (bw, bh), tint)
        glass = Image.alpha_composite(patch, tint_layer)
        # Subtle frosted micro-grain on the glass itself
        g_rgb = add_film_grain(glass.convert("RGB"), sigma=2.4, seed=91).convert("RGBA")

        # Specular glass rim & top bevel highlight
        r_hi = Image.new("RGBA", (bw * 4, bh * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(r_hi)
        d.rounded_rectangle((2, 2, bw * 4 - 3, bh * 4 - 3), radius=radius * 4 - 2, outline=rim_col, width=4)
        d.line((radius * 3, 6, bw * 4 - radius * 3, 6), fill=top_glint, width=4)
        rim = r_hi.resize((bw, bh), Image.Resampling.LANCZOS)
        g_rgb = Image.alpha_composite(g_rgb, rim)

        layer = Image.new("RGBA", comp.size, (0, 0, 0, 0))
        layer.paste(g_rgb, (x0, y0), mask)
        comp = Image.alpha_composite(comp, layer)

    if is_dark:
        # Top-left smoked glass badge (ABOUT ME · 03:00)
        apply_frosted_box((22, 22, 260, 62), 20, (11, 18, 30, 178), (132, 212, 250, 105), (168, 234, 255, 130))
        # Bottom smoked obsidian frosted bio sheet (sits cleanly below chin & collar)
        apply_frosted_box((20, 386, 652, 560), 26, (10, 17, 29, 196), (130, 212, 252, 110), (170, 235, 255, 145))
    else:
        # Top-left frosted cotton glass badge (ABOUT ME · DAY)
        apply_frosted_box((22, 22, 236, 62), 20, (255, 255, 255, 192), (255, 255, 255, 235), (255, 255, 255, 250))
        # Bottom luminous frosted cotton bio sheet
        apply_frosted_box((20, 386, 652, 560), 26, (255, 255, 255, 206), (255, 255, 255, 240), (255, 255, 255, 255))

    buf = io.BytesIO()
    comp.convert("RGB").save(buf, format="JPEG", quality=86, optimize=True)
    raw = buf.getvalue()
    print(f"PLATE OK ({theme_key}): {len(raw)} bytes JPEG")
    return f"data:image/jpeg;base64,{base64.b64encode(raw).decode('ascii')}"


def load_signoff_sticker_uri(theme_key: str) -> str:
    """Load Day (#39 cozy hug) or Night (#52 paw-futon sleep, moonlit graded) transparent PNG data URI."""
    is_dark = theme_key == "dark"
    p = ART_DIR / ("signoff-night.png" if is_dark else "signoff-day.png")
    im = Image.open(p).convert("RGBA")
    if is_dark:
        alpha = im.getchannel("A")
        graded = grade_night_studio(im.convert("RGB"), strength=0.44, vignette=0.0).convert("RGBA")
        graded.putalpha(alpha)
        im = graded
    # Resize cleanly to 2x target display size (~188px max) so SVG stays ultra-lean & sharp
    im.thumbnail((188, 168), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def svg_card_defs(uid: str, t: dict, x: float, y: float, w: float, h: float, rx: float, accent: str, is_dark: bool) -> str:
    """Shared Material A 5-layer <defs>: dual Gaussian shadow, 11-o'clock sheen, backlit bloom, dot grid, specular rims."""
    bloom_0 = "0.20" if is_dark else "0.14"
    bloom_1 = "0.065" if is_dark else "0.045"
    glint_op = "0.55" if is_dark else "0.65"
    return f'''    <filter id="{uid}-sh" x="-18%" y="-18%" width="136%" height="146%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="1.6" result="b1"/>
      <feOffset dx="0" dy="1.8" in="b1" result="o1"/>
      <feFlood flood-color="{t["sh_contact"]}" flood-opacity="{t["sh_contact_op"]}" result="c1"/>
      <feComposite in="c1" in2="o1" operator="in" result="s1"/>
      <feGaussianBlur in="SourceAlpha" stdDeviation="9.5" result="b2"/>
      <feOffset dx="0" dy="8.5" in="b2" result="o2"/>
      <feFlood flood-color="{t["sh_amb"]}" flood-opacity="{t["sh_amb_op"]}" result="c2"/>
      <feComposite in="c2" in2="o2" operator="in" result="s2"/>
      <feMerge>
        <feMergeNode in="s2"/>
        <feMergeNode in="s1"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <linearGradient id="{uid}-surf" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["surf_top"]}"/>
      <stop offset="52%" stop-color="{t["surf_mid"]}"/>
      <stop offset="100%" stop-color="{t["surf_bot"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-bloom" cx="86%" cy="14%" r="64%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{bloom_0}"/>
      <stop offset="46%" stop-color="{accent}" stop-opacity="{bloom_1}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-rim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["rim_top"]}"/>
      <stop offset="36%" stop-color="{t["rim_mid"]}"/>
      <stop offset="100%" stop-color="{t["rim_bot"]}"/>
    </linearGradient>
    <linearGradient id="{uid}-lip" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["lip_color"]}" stop-opacity="{t["lip_op0"]}"/>
      <stop offset="26%" stop-color="{t["lip_color"]}" stop-opacity="{t["lip_op1"]}"/>
      <stop offset="60%" stop-color="{t["lip_color"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-glint" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="{glint_op}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="{uid}-dots" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.6" fill="{t["dot_color"]}" opacity="{t["dot_op"]}"/>
    </pattern>
    <radialGradient id="{uid}-dotgrad" cx="84%" cy="16%" r="62%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <mask id="{uid}-dotmask">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{uid}-dotgrad)"/>
    </mask>
    <clipPath id="{uid}-clip"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'''


def svg_card_body(uid: str, x: float, y: float, w: float, h: float, rx: float, extra_clipped: str = "") -> str:
    """Render the 5-layer physical Material A card base + specular bevel + top central glint."""
    glint_w = min(124.0, w * 0.42)
    gx0 = x + (w - glint_w) / 2.0
    return f'''  <!-- Material A: Dual Gaussian shadow + directional porcelain/obsidian slab -->
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{uid}-surf)" filter="url(#{uid}-sh)"/>
  <g clip-path="url(#{uid}-clip)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{uid}-bloom)"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{uid}-dots)" mask="url(#{uid}-dotmask)"/>
{extra_clipped}
  </g>
  <!-- Outer directional gradient rim + 1px inner specular bevel + top accent glint -->
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="url(#{uid}-rim)" stroke-width="1.1"/>
  <rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{w - 2:.1f}" height="{h - 2:.1f}" rx="{max(1.0, rx - 1):.1f}" fill="none" stroke="url(#{uid}-lip)" stroke-width="1"/>
  <line x1="{gx0:.1f}" y1="{y + 0.7:.1f}" x2="{gx0 + glint_w:.1f}" y2="{y + 0.7:.1f}" stroke="url(#{uid}-glint)" stroke-width="1.2" stroke-linecap="round"/>'''


def three_eyed_cat_svg(x: float, y: float, scale: float, t: dict, animate: bool = True, uid: str = "hc") -> str:
    """Refined Hennyano 3-eyed obsidian brand seal with glossy sheen & softly luminous rainbow ring eyes."""
    anim = (
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 -3.8;0 0" dur="3.0s" calcMode="spline" '
        'keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>'
        if animate
        else ""
    )
    return f'''  <g transform="translate({x}, {y}) scale({scale})">
    <g>
      {anim}
      <path d="M-19,-4 L-15,-20 L-5,-12 Q0,-14 5,-12 L15,-20 L19,-4 C23,8 17,18 0,18 C-17,18 -23,8 -19,-4 Z"
            fill="url(#{uid}-body)" stroke="{t["cat_rim"]}" stroke-width="1.15"/>
      <!-- Subtle specular crown sheen on glossy obsidian seal -->
      <path d="M-11,-9 Q0,-12.5 11,-9" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" opacity="0.22"/>
      <ellipse cx="-10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_bot"]}"/>
      <ellipse cx="10" cy="17.5" rx="3.4" ry="2.2" fill="{t["cat_bot"]}"/>
      <circle cx="-10.5" cy="2.5" r="4.1" fill="none" stroke="#5CE1FF" stroke-width="2.1"/>
      <circle cx="0" cy="1.8" r="4.3" fill="none" stroke="#A6F5D2" stroke-width="2.1"/>
      <circle cx="10.5" cy="2.5" r="4.1" fill="none" stroke="#F8B4D9" stroke-width="2.1"/>
      <circle cx="-11.7" cy="1.2" r="0.9" fill="#FFFFFF" opacity="0.82"/>
      <circle cx="-1.2" cy="0.5" r="0.9" fill="#FFFFFF" opacity="0.82"/>
      <circle cx="9.3" cy="1.2" r="0.9" fill="#FFFFFF" opacity="0.82"/>
    </g>
  </g>'''


def build_masthead_svg(theme_key: str) -> str:
    """Typographic jewelry masthead: legible etched cat-ear PROFILE crest, plump 白龙, glossy Hennyano seal."""
    t = THEMES[theme_key]
    cat = three_eyed_cat_svg(282, 72, 0.76, t, animate=True, uid="mhcat")
    ff = font_face_css("masthead_wm", "masthead_en", "masthead_cn_display", "masthead_cn_tag")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="138" viewBox="0 0 360 138" role="img" aria-label="白龙 Bailong Hakuryu — 让 Agent 记得走过的路，也让工具安静地解决问题。">
  <defs>
    <clipPath id="wm-clip"><rect x="66" y="0" width="228" height="23"/></clipPath>
    <linearGradient id="wm-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["wm_top"]}"/>
      <stop offset="100%" stop-color="{t["wm_bot"]}"/>
    </linearGradient>
    <linearGradient id="mhcat-body" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["cat_top"]}"/>
      <stop offset="100%" stop-color="{t["cat_bot"]}"/>
    </linearGradient>
    <linearGradient id="crest-rule" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["cyan"]}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .wm {{
      font-family: "AtWm", "Outfit", sans-serif;
      font-size: 27px;
      font-weight: 800;
      letter-spacing: 7px;
      fill: url(#wm-grad);
      text-anchor: middle;
    }}
    .eyebrow {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 11.4px;
      font-weight: 700;
      letter-spacing: 3.2px;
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

  <!-- Signature etched cat-ear PROFILE crest (legible in both Light & Dark!) -->
  <g clip-path="url(#wm-clip)">
    <text x="184" y="26" class="wm">PROFILE</text>
    <path d="M152.3,8.5 L155.0,2.5 L159.0,6.8 Z" fill="url(#wm-grad)"/>
    <path d="M169.0,8.5 L166.3,2.5 L162.3,6.8 Z" fill="url(#wm-grad)"/>
  </g>
  <line x1="94" y1="24" x2="266" y2="24" stroke="url(#crest-rule)" stroke-width="1"/>

  <text x="167" y="43" class="eyebrow" text-anchor="end">Bailong</text>
  <g transform="translate(180, 39)" fill="{t["cyan"]}">
    <path d="{SPARKLE}">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="3.2s" repeatCount="indefinite"/>
    </path>
  </g>
  <text x="193" y="43" class="eyebrow" text-anchor="start">Hakuryu</text>

  <!-- Left balancing trio of pastel sunlit bubbles -->
  <circle cx="80" cy="76" r="5.6" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.9"/>
  <circle cx="66" cy="63" r="3.1" fill="{t["sakura"]}" opacity="0.72"/>
  <circle cx="94" cy="86" r="2.6" fill="{t["mint"]}" opacity="0.72"/>
  <g transform="translate(95, 59) scale(0.76)" fill="{t["cyan"]}" opacity="0.85">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.8s" repeatCount="indefinite"/></path>
  </g>

  <text x="186.5" y="96" class="name-shadow">白龙</text>
  <text x="184" y="93.5" class="name">白龙</text>

{cat}

  <circle cx="14" cy="122" r="1.5" fill="{t["cyan"]}" opacity="0.55"/>
  <text x="180" y="126" class="tagline">让 <tspan class="tag-en">Agent</tspan> 记得走过的路，也让工具安静地解决问题。</text>
  <circle cx="346" cy="122" r="1.5" fill="{t["sakura"]}" opacity="0.55"/>
</svg>
'''


def build_whisper_svg(theme_key: str) -> str:
    """Material D recessed frosted telemetry slot (380x46 -> width=360) with 12-phrase stepped SMIL typewriter."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    ff = font_face_css("whisper_mono", "whisper_cn")
    font_size = 11.1
    slot = 4.4
    total = slot * len(WHISPERS)
    anchor_x = 37.0

    def char_width(ch: str) -> float:
        if ord(ch) > 0x2E80:
            return 13.2
        return 6.76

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
            c_vals.append(f"{round(cum[1] + 1.8, 2)} 0")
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
            c_vals.append(f"{round(w + 1.8, 2)} 0")

        erase_steps = list(range(n - 2, -1, -2))
        if not erase_steps or erase_steps[-1] != 0:
            erase_steps.append(0)
        for j, ch_idx in enumerate(erase_steps, start=1):
            ts = hold_end + ((erase_end - hold_end) * j / len(erase_steps))
            w = cum[ch_idx]
            times.append(ts)
            w_vals.append(round(w + (1.0 if ch_idx > 0 else 0.0), 2))
            c_vals.append(f"{round(w + (1.8 if ch_idx > 0 else 0.0), 2)} 0")

        kt_str = ";".join(kt(sec) for sec in times)
        w_str = ";".join(f"{v:.2f}" for v in w_vals)
        c_str = ";".join(c_vals)

        init_w = w_vals[0]
        masks_xml.append(
            f'    <mask id="tm{idx}">\n'
            f'      <rect x="{anchor_x - 1.0:.2f}" y="0" width="{init_w:.2f}" height="46" fill="#FFFFFF">\n'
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
            f'    <text y="26.5" class="{line_cls}" mask="url(#tm{idx})">{tspans_str}</text>\n'
            f'    <rect class="cursor" x="{anchor_x:.2f}" y="15.5" width="1.9" height="14" rx="0.95">\n'
            f'      <animateTransform attributeName="transform" type="translate" dur="{total:.1f}s" calcMode="discrete" repeatCount="indefinite"\n'
            f'                        values="{c_str}" keyTimes="{kt_str}"/>\n'
            f'      <animate attributeName="opacity" values="1;0;1" dur="0.78s" calcMode="discrete" repeatCount="indefinite"/>\n'
            f'    </rect>\n'
            f'  </g>'
        )

    led_glow = "0.42" if is_dark else "0.28"
    rim_glint = "0.35" if is_dark else "0.90"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="380" height="46" viewBox="0 0 380 46" role="img" aria-label="白龙的动态打字介绍">
  <defs>
    <filter id="wh-sh" x="-10%" y="-25%" width="120%" height="175%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="4.5" result="b"/>
      <feOffset dx="0" dy="3.5" in="b" result="o"/>
      <feFlood flood-color="{t["sh_amb"]}" flood-opacity="{"0.52" if is_dark else "0.085"}" result="c"/>
      <feComposite in="c" in2="o" operator="in" result="s"/>
      <feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="wh-slot" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["slot_top"]}"/>
      <stop offset="100%" stop-color="{t["slot_bot"]}"/>
    </linearGradient>
    <linearGradient id="wh-sheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="{"0.08" if is_dark else "0.55"}"/>
      <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="led-halo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="{led_glow}"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="wh-clip"><rect x="10" y="7" width="360" height="31" rx="15.5"/></clipPath>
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
      font-size: 12.8px;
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

  <!-- Material D: Precision frosted recessed status slot -->
  <rect x="10" y="7" width="360" height="31" rx="15.5" fill="url(#wh-slot)" filter="url(#wh-sh)"/>
  <g clip-path="url(#wh-clip)">
    <rect x="10" y="7" width="360" height="31" fill="url(#wh-sheen)"/>
    <line x1="28" y1="8" x2="352" y2="8" stroke="{t["lip_color"]}" stroke-width="1" opacity="{rim_glint}"/>
  </g>
  <rect x="10" y="7" width="360" height="31" rx="15.5" fill="none" stroke="{t["slot_border"]}" stroke-width="1.05"/>

  <!-- Left softly breathing sky-cyan status LED -->
  <circle cx="26" cy="22.5" r="7" fill="url(#led-halo)">
    <animate attributeName="opacity" values="0.4;1;0.4" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <circle cx="26" cy="22.5" r="2.7" fill="{t["cyan"]}"/>
  <circle cx="25.1" cy="21.6" r="0.85" fill="#FFFFFF" opacity="0.85"/>

  <!-- Right subtle etched cat-paw seal -->
  <g transform="translate(358, 22.8) rotate(12) scale(0.41)" fill="{t["cyan"]}" opacity="0.34">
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
    """Material C translucent enamel acrylic keycap with curved inner glass bevel & cyan caustic shadow (66x70)."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    ff = font_face_css("sns_en")
    if is_dark:
        g0, g1, g2 = "#1D4468", "#122C47", "#0D2036"
        rim_top, rim_bot = "#66E0FF", "#1E4266"
        sh_col, sh_op = "#38BDF8", "0.26"
        top_lip = "#9EEBFF"
        bot_bounce = "#38C6F0"
        icon_col = "#ECF9FF"
    else:
        g0, g1, g2 = "#54CEFA", "#20A9E4", "#1389C4"
        rim_top, rim_bot = "#CEF4FF", "#107DB5"
        sh_col, sh_op = "#20A8E0", "0.32"
        top_lip = "#FFFFFF"
        bot_bounce = "#8CE6FF"
        icon_col = "#FFFFFF"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="66" height="70" viewBox="0 0 66 70" role="img" aria-label="{escape(aria_label)}">
  <defs>
    <filter id="kc-sh" x="-30%" y="-25%" width="160%" height="170%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="4.8" result="b"/>
      <feOffset dx="0" dy="5" in="b" result="o"/>
      <feFlood flood-color="{sh_col}" flood-opacity="{sh_op}" result="c"/>
      <feComposite in="c" in2="o" operator="in" result="s"/>
      <feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="kc-fill" x1="12%" y1="0%" x2="88%" y2="100%">
      <stop offset="0%" stop-color="{g0}"/>
      <stop offset="54%" stop-color="{g1}"/>
      <stop offset="100%" stop-color="{g2}"/>
    </linearGradient>
    <linearGradient id="kc-rim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{rim_top}" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="{rim_bot}" stop-opacity="0.72"/>
    </linearGradient>
    <clipPath id="kc-clip"><rect x="13" y="6" width="40" height="40" rx="12"/></clipPath>
  </defs>
  <style>
{ff}
    .lbl {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 10.6px;
      font-weight: 700;
      letter-spacing: 0.35px;
      fill: {t["muted"]};
      text-anchor: middle;
    }}
  </style>

  <!-- Material C: Translucent glazed acrylic keycap + caustic shadow -->
  <rect x="13" y="6" width="40" height="40" rx="12" fill="url(#kc-fill)" filter="url(#kc-sh)"/>
  <g clip-path="url(#kc-clip)">
    <!-- Soft curved skylight sheen -->
    <ellipse cx="33" cy="5" rx="22" ry="12" fill="{top_lip}" opacity="{"0.20" if is_dark else "0.34"}"/>
    <!-- Internal bottom optical bounce-light -->
    <ellipse cx="33" cy="46" rx="16" ry="5" fill="{bot_bounce}" opacity="{"0.26" if is_dark else "0.38"}"/>
  </g>
  <rect x="13" y="6" width="40" height="40" rx="12" fill="none" stroke="url(#kc-rim)" stroke-width="1.1"/>
  <rect x="14.2" y="7.2" width="37.6" height="37.6" rx="10.8" fill="none" stroke="{top_lip}" stroke-width="0.9" stroke-opacity="{"0.28" if is_dark else "0.52"}"/>
  <g transform="translate(24, 17)" fill="{icon_col}" stroke="{icon_col}">{icon_svg}</g>
  <text x="33" y="62.5" class="lbl">{escape(short_label)}</text>
</svg>
'''


def build_section_rule_svg(theme_key: str, en_label: str, cn_label: str) -> str:
    """Tapered specular hairline section divider with glowing ✦ ticks (340x38)."""
    t = THEMES[theme_key]
    ff = font_face_css("sec_en", "sec_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="38" viewBox="0 0 340 38" role="img" aria-label="{escape(en_label)} {escape(cn_label)}">
  <defs>
    <linearGradient id="wl" x1="10" y1="0" x2="104" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0.88"/>
    </linearGradient>
    <linearGradient id="wr" x1="236" y1="0" x2="330" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .en {{
      font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12.2px;
      font-weight: 700;
      letter-spacing: 2.9px;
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
  <line x1="10" y1="13" x2="96" y2="13" stroke="url(#wl)" stroke-width="1.15" stroke-linecap="round"/>
  <circle cx="101.5" cy="13" r="1.4" fill="{t["mint"]}" opacity="0.85"/>
  <g transform="translate(110.5, 13) scale(0.78)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <text x="170" y="17" class="en">{escape(en_label)}</text>
  <g transform="translate(229.5, 13) scale(0.78)" fill="{t["cyan"]}"><path d="{SPARKLE}"/></g>
  <circle cx="238.5" cy="13" r="1.4" fill="{t["sakura"]}" opacity="0.85"/>
  <line x1="244" y1="13" x2="330" y2="13" stroke="url(#wr)" stroke-width="1.15" stroke-linecap="round"/>
  <text x="170" y="34" class="cn">{escape(cn_label)}</text>
</svg>
'''


def build_profile_dossier_svg(theme_key: str) -> str:
    """Left Diptych Plate (360x316, inner 336x290): Material A cotton/obsidian dossier + recessed pearl/glass medallions."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    ff = font_face_css("dossier_en", "dossier_cn", "nacho_mono")
    defs_mat = svg_card_defs("pd", t, 12, 8, 336, 290, 18, t["cyan"], is_dark)
    body_mat = svg_card_body("pd", 12, 8, 336, 290, 18)

    medallions = [
        (
            74,
            "Memory",
            t["cyan"],
            f'<circle cx="0" cy="-6.2" r="2.5" stroke="{t["cyan"]}"/><circle cx="-7.2" cy="4.8" r="2.2"/><circle cx="7.2" cy="4.8" r="2.2"/>'
            '<path d="M-1.4,-4 L-5.8,2.8 M1.4,-4 L5.8,2.8 M-4.8,4.8 L4.8,4.8"/>'
            f'<path d="M8.8,-8.8 C9.2,-7.3 9.8,-6.7 11.2,-6.3 C9.8,-5.9 9.2,-5.3 8.8,-3.8 C8.4,-5.3 7.8,-5.9 6.4,-6.3 C7.8,-6.7 8.4,-7.3 8.8,-8.8 Z" fill="{t["cyan"]}" stroke="none"/>',
        ),
        (
            180,
            "Win32 Tools",
            t["mint"],
            '<path d="M0,-9.6 L7.6,-6.5 V0.5 C7.6,5.2 4.4,8.8 0,10.3 C-4.4,8.8 -7.6,5.2 -7.6,0.5 V-6.5 Z"/>'
            f'<rect x="-3.1" y="-0.6" width="6.2" height="5.0" rx="1.2" stroke="{t["mint"]}"/>'
            f'<path d="M-1.7,-0.6 V-2.5 A1.7,1.7 0 0 1 1.7,-2.5 V-0.6" stroke="{t["mint"]}"/>',
        ),
        (
            286,
            "Nachoneko",
            t["sakura"],
            '<path d="M-8.6,4.8 L-6.7,-6.2 L-1.9,-2.1 Q0,-2.9 1.9,-2.1 L6.7,-6.2 L8.6,4.8 C8.6,9.1 4.8,10.6 0,10.6 C-4.8,10.6 -8.6,9.1 -8.6,4.8 Z"/>'
            '<path d="M-4.0,3.0 Q-2.9,1.9 -1.7,3.0 M1.7,3.0 Q2.9,1.9 4.0,3.0"/>'
            '<path d="M-1.7,5.9 Q0,7.5 1.7,5.9"/>'
            f'<circle cx="-5.2" cy="5.5" r="1.4" fill="{t["sakura"]}" stroke="none" opacity="0.9"/>'
            f'<circle cx="5.2" cy="5.5" r="1.4" fill="{t["sakura"]}" stroke="none" opacity="0.9"/>'
            f'<circle cx="5.2" cy="-3.0" r="1.25" fill="{t["cyan"]}" stroke="none"/>',
        ),
    ]
    med_defs = []
    med_xml = []
    for idx, (cx, label, acc, icon) in enumerate(medallions):
        med_defs.append(
            f'    <radialGradient id="mw-g{idx}" cx="50%" cy="50%" r="50%">\n'
            f'      <stop offset="0%" stop-color="{acc}" stop-opacity="{"0.26" if is_dark else "0.14"}"/>\n'
            f'      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>\n'
            f'    </radialGradient>'
        )
        med_xml.append(
            f'  <!-- Recessed pearl well / smoked-glass socket -->\n'
            f'  <circle cx="{cx}" cy="204" r="26" fill="url(#pd-well)" stroke="{t["well_rim"]}" stroke-width="1.15"/>\n'
            f'  <circle cx="{cx}" cy="204" r="24.6" fill="url(#mw-g{idx})"/>\n'
            f'  <path d="M{cx - 17},222 A25,25 0 0 0 {cx + 17},222" fill="none" stroke="{t["lip_color"]}" stroke-width="1" opacity="{"0.22" if is_dark else "0.95"}"/>\n'
            f'  <g transform="translate({cx}, 204)" fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{icon}</g>\n'
            f'  <text x="{cx}" y="245" class="med-lbl" text-anchor="middle">{escape(label)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="316" viewBox="0 0 360 316" role="img" aria-label="白龙 STATUS 与 LIKES">
  <defs>
{defs_mat}
    <linearGradient id="pd-well" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["well_top"]}"/>
      <stop offset="100%" stop-color="{t["well_bot"]}"/>
    </linearGradient>
    <linearGradient id="pd-rule" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.82"/>
      <stop offset="72%" stop-color="{t["cyan"]}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
{chr(10).join(med_defs)}
  </defs>
  <style>
{ff}
    .sec {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 2.2px; fill: {t["cyan"]}; }}
    .idx {{ font-family: "AtMono", "JetBrains Mono", monospace; font-size: 8.6px; font-weight: 500; letter-spacing: 0.9px; fill: {t["muted"]}; opacity: 0.85; }}
    .key {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.4px; font-weight: 700; letter-spacing: 1px; fill: {t["cyan"]}; }}
    .val {{ font-family: "AtQuick", "AtMarker", sans-serif; font-size: 11.9px; font-weight: 700; fill: {t["ink"]}; }}
    .val-cn {{ font-family: "AtMarker", "LXGW Marker Gothic", sans-serif; font-size: 12.1px; font-weight: 400; fill: {t["ink"]}; }}
    .med-lbl {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11px; font-weight: 700; fill: {t["body"]}; }}
    .motto {{ font-family: "AtMono", "JetBrains Mono", monospace; font-size: 8.6px; font-weight: 500; fill: {t["muted"]}; text-anchor: middle; }}
  </style>

{body_mat}

  <!-- Subtle monograph registration ticks -->
  <path d="M24,20 V26 M21,23 H27" stroke="{t["cyan"]}" stroke-width="0.9" opacity="0.34"/>
  <text x="328" y="34" class="idx" text-anchor="end">NO. 01 · DOSSIER</text>

  <!-- STATUS section -->
  <text x="36" y="36" class="sec">STATUS</text>
  <line x1="30" y1="44" x2="328" y2="44" stroke="url(#pd-rule)" stroke-width="1.1"/>
  <g transform="translate(30, 44)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

  <text x="36" y="69" class="key">ROLE</text>
  <text x="100" y="69" class="val">Agent &amp; Windows <tspan class="val-cn">开发者</tspan></text>
  <text x="36" y="94" class="key">FOCUS</text>
  <text x="100" y="94" class="val">Agent Memory · RAG · Eval</text>
  <text x="36" y="119" class="key">STACK</text>
  <text x="100" y="119" class="val">Python · TS · C++ · PowerShell</text>

  <!-- LIKES section -->
  <text x="36" y="152" class="sec">LIKES</text>
  <line x1="30" y1="160" x2="328" y2="160" stroke="url(#pd-rule)" stroke-width="1.1"/>
  <g transform="translate(30, 160)" fill="{t["cyan"]}">
    <path d="M0,-3.8 C0.4,-1.2 1.2,-0.4 3.8,0 C1.2,0.4 0.4,1.2 0,3.8 C-0.4,1.2 -1.2,0.4 -3.8,0 C-1.2,-0.4 -0.4,-1.2 0,-3.8 Z"/>
  </g>

{chr(10).join(med_xml)}

  <!-- Clean hairline engineering motto footer -->
  <line x1="32" y1="264" x2="328" y2="264" stroke="{t["divider"]}" stroke-width="1" stroke-dasharray="2.5 3.5"/>
  <text x="180" y="282" class="motto">Context first · Evidence driven · Reversible</text>
</svg>
'''


def build_profile_nacho_svg(theme_key: str, plate_uri: str) -> str:
    """Right Diptych Collector's Acrylic Photo Plate (360x316, inner 336x290): Painted Nacho + Optical Frosted Glass Bio."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    ff = font_face_css("nacho_en", "nacho_cn", "nacho_sign")
    pill_label = "ABOUT ME · 03:00" if is_dark else "ABOUT ME · DAY"
    pill_cx = 82.5 if is_dark else 76.5
    bio_ink = "#F2F9FD" if is_dark else "#1C2E40"
    bio_body = "#C9DCEB" if is_dark else "#354E64"
    sign_col = "#9CC2DA" if is_dark else "#5B778F"
    tag_col = "#7EE1FC" if is_dark else "#118BB8"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="316" viewBox="0 0 360 316" role="img" aria-label="关于白龙与 Nachoneko — 你好，我是白龙">
  <defs>
    <filter id="pn-sh" x="-18%" y="-18%" width="136%" height="146%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="1.6" result="b1"/>
      <feOffset dx="0" dy="1.8" in="b1" result="o1"/>
      <feFlood flood-color="{t["sh_contact"]}" flood-opacity="{t["sh_contact_op"]}" result="c1"/>
      <feComposite in="c1" in2="o1" operator="in" result="s1"/>
      <feGaussianBlur in="SourceAlpha" stdDeviation="9.5" result="b2"/>
      <feOffset dx="0" dy="8.5" in="b2" result="o2"/>
      <feFlood flood-color="{t["sh_amb"]}" flood-opacity="{t["sh_amb_op"]}" result="c2"/>
      <feComposite in="c2" in2="o2" operator="in" result="s2"/>
      <feMerge>
        <feMergeNode in="s2"/>
        <feMergeNode in="s1"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <linearGradient id="pn-rim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["rim_top"]}"/>
      <stop offset="38%" stop-color="{t["rim_mid"]}"/>
      <stop offset="100%" stop-color="{t["rim_bot"]}"/>
    </linearGradient>
    <linearGradient id="pn-lip" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["lip_color"]}" stop-opacity="{"0.38" if is_dark else "0.95"}"/>
      <stop offset="30%" stop-color="{t["lip_color"]}" stop-opacity="{"0.10" if is_dark else "0.30"}"/>
      <stop offset="65%" stop-color="{t["lip_color"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pn-clip"><rect x="12" y="8" width="336" height="290" rx="18"/></clipPath>
  </defs>
  <style>
{ff}
    .pill {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 9.2px; font-weight: 700; letter-spacing: 1.5px; fill: {tag_col}; text-anchor: middle; }}
    .hello {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 14.2px; font-weight: 400; letter-spacing: 0.4px; fill: {bio_ink}; stroke: {bio_ink}; stroke-width: 0.35; paint-order: stroke; }}
    .bio {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 11.7px; font-weight: 400; letter-spacing: 0.15px; fill: {bio_body}; }}
    .sign {{ font-family: "AtCaveat", "Caveat", cursive; font-size: 13.0px; font-weight: 600; fill: {sign_col}; }}
  </style>

  <!-- Collector's Acrylic Photo Plate elevation shadow -->
  <rect x="12" y="8" width="336" height="290" rx="18" fill="{t["surf_mid"]}" filter="url(#pn-sh)"/>

  <!-- 2x Retina Painted Nachoneko + Pillow Optical Frosted Glass Bio Sheet -->
  <g clip-path="url(#pn-clip)">
    <image href="{plate_uri}" x="12" y="8" width="336" height="290" preserveAspectRatio="xMidYMid slice"/>
  </g>

  <!-- Acrylic plate specular outer border + inner top bevel -->
  <rect x="12" y="8" width="336" height="290" rx="18" fill="none" stroke="url(#pn-rim)" stroke-width="1.15"/>
  <rect x="13" y="9" width="334" height="288" rx="17" fill="none" stroke="url(#pn-lip)" stroke-width="1"/>

  <!-- Top-left frosted pill native text -->
  <text x="{pill_cx:.1f}" y="32.5" class="pill">{pill_label}</text>

  <!-- Bottom optical frosted glass sheet native crisp typography -->
  <text x="34" y="224" class="hello">你好，我是白龙</text>
  <text x="316" y="224" class="sign" text-anchor="end">Insp. Nachoneko</text>
  <g transform="translate(323.5, 221)" fill="{t["sakura"]}" opacity="0.92"><path d="{HEART}"/></g>
  <text x="34" y="248" class="bio">比起堆叠功能，更在意系统能否真正复用过去的经验，</text>
  <text x="34" y="268" class="bio">也偏爱原生、克制、随时可撤销的工具与清亮猫系世界。</text>
</svg>
'''


def build_work_svg(theme_key: str, cfg: dict, is_flagship: bool) -> str:
    """Unified 5-layer Material A Works Exhibit Plate (360x166 flagship / 360x144 companion)."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    acc_key = cfg["accent"]
    acc = t[acc_key]
    acc_deep = t[f"{acc_key}_deep"]
    acc_soft = t[f"{acc_key}_soft"]
    uid = f"wk-{cfg['slug']}"

    vh = 166 if is_flagship else 144
    ch = 140 if is_flagship else 118
    rx = 18 if is_flagship else 16

    font_keys = ["works_title", "works_pill", "works_mono", f"work_{cfg['slug']}_cn"]
    ff = font_face_css(*font_keys)
    defs_mat = svg_card_defs(uid, t, 12, 8, 336, ch, rx, acc, is_dark)
    bg_art = cfg["bg_art"].format(acc=acc)
    body_mat = svg_card_body(uid, 12, 8, 336, ch, rx, extra_clipped=f"    {bg_art}")

    # Pill & medallion geometry
    my = 48 if is_flagship else 44
    mr = 18.5 if is_flagship else 16.0
    pill_y = 33 if is_flagship else 31
    pill_x = cfg["pill_x"]
    pill_w = cfg["pill_w"]
    idx_label = cfg["index"]

    footer_xml = ""
    if is_flagship:
        footer_xml = f'''  <line x1="30" y1="119" x2="330" y2="119" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="30" y="135.5" class="w-meta">{escape(cfg["meta"])}</text>
  <g transform="translate(324, 132)" fill="none" stroke="{acc}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" opacity="0.86">
    <path d="M-3.4,3.4 L3.4,-3.4 M-1.4,-3.4 H3.4 V1.4"/>
  </g>'''
    else:
        footer_xml = f'''  <g transform="translate(325, 108)" fill="none" stroke="{acc}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.82">
    <path d="M-3,3 L3,-3 M-1.2,-3 H3 V1.2"/>
  </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="{vh}" viewBox="0 0 360 {vh}" role="img" aria-labelledby="wt wd">
  <title id="wt">{escape(cfg["title"])} — {escape(cfg["subtitle"])}</title>
  <desc id="wd">{escape(cfg["line1"] + cfg["line2"])}</desc>
  <defs>
{defs_mat}
    <linearGradient id="{uid}-well" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["well_top"]}"/>
      <stop offset="100%" stop-color="{t["well_bot"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-wglow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="{"0.28" if is_dark else "0.15"}"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-pill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{acc_soft}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="{"0.16" if is_dark else "0.14"}"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .w-idx {{ font-family: "AtMono", "JetBrains Mono", monospace; font-size: 8.2px; font-weight: 500; letter-spacing: 0.9px; fill: {t["muted"]}; opacity: 0.8; }}
    .w-title {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: {"16.0" if is_flagship else "15.2"}px; font-weight: 700; letter-spacing: -0.2px; fill: {t["ink"]}; }}
    .w-sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.5px; font-weight: 400; fill: {t["muted"]}; }}
    .w-body {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 11.7px; font-weight: 400; fill: {t["body"]}; }}
    .w-pill {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.0px; font-weight: 700; fill: {acc_deep}; }}
    .w-meta {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 9.7px; font-weight: 500; fill: {t["muted"]}; }}
  </style>

{body_mat}

  <!-- Monograph index & registration tick -->
  <path d="M23,20 V25 M20.5,22.5 H25.5" stroke="{acc}" stroke-width="0.85" opacity="0.38"/>
  <text x="330" y="24" class="w-idx" text-anchor="end">{escape(idx_label)}</text>

  <!-- Sculpted recessed pearl/obsidian medallion well -->
  <circle cx="48" cy="{my}" r="{mr}" fill="url(#{uid}-well)" stroke="{t["well_rim"]}" stroke-width="1.15"/>
  <circle cx="48" cy="{my}" r="{mr - 1.4:.1f}" fill="url(#{uid}-wglow)"/>
  <g transform="translate(48, {my}) scale({"0.95" if is_flagship else "0.84"})" fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    {cfg["icon"].format(acc=acc, blush=t["sakura"])}
  </g>

  <text x="76" y="{my - 2}" class="w-title">{escape(cfg["title"])}</text>
  <text x="76" y="{my + 13.5}" class="w-sub">{escape(cfg["subtitle"])}</text>

  <!-- Translucent enameled glass language chip -->
  <rect x="{pill_x}" y="{pill_y}" width="{pill_w}" height="19.5" rx="9.75" fill="url(#{uid}-pill)" stroke="{acc}" stroke-opacity="{"0.36" if is_dark else "0.28"}" stroke-width="0.85"/>
  <line x1="{pill_x + 8}" y1="{pill_y + 1}" x2="{pill_x + pill_w - 8}" y2="{pill_y + 1}" stroke="{t["lip_color"]}" stroke-width="0.8" opacity="{"0.35" if is_dark else "0.85"}"/>
  <circle cx="{pill_x + 9.5}" cy="{pill_y + 9.75}" r="2.2" fill="{acc}"/>
  <text x="{pill_x + (pill_w + 8) / 2:.1f}" y="{pill_y + 13.2}" class="w-pill" text-anchor="middle">{escape(cfg["lang"])}</text>

  <text x="30" y="{88 if is_flagship else 82}" class="w-body">{escape(cfg["line1"])}</text>
  <text x="30" y="{106.5 if is_flagship else 101}" class="w-body">{escape(cfg["line2"])}</text>

{footer_xml}
</svg>
'''


def build_signoff_svg(theme_key: str, sticker_uri: str) -> str:
    """Colophon Signoff (360x114): Material A frosted speech capsule + grounded Day (#39) / 3AM Night (#52) Nacho & Hennyano."""
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    ff = font_face_css("signoff_sub", "signoff_main", "signoff_kana")
    defs_mat = svg_card_defs("sg", t, 12, 16, 232, 74, 16, t["cyan"], is_dark)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="114" viewBox="0 0 360 114" role="img" aria-label="谢谢你路过这间小小的代码房间，またね，下一段记忆见">
  <defs>
{defs_mat}
    <radialGradient id="sg-ground" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["sh_contact"]}" stop-opacity="{"0.55" if is_dark else "0.14"}"/>
      <stop offset="100%" stop-color="{t["sh_contact"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
{ff}
    .b-sub {{ font-family: "AtXiaoWei", "ZCOOL XiaoWei", serif; font-size: 11.4px; font-weight: 400; letter-spacing: 0.35px; fill: {t["muted"]}; text-anchor: middle; }}
    .b-main {{ font-family: "AtKuaiLe", "AtYusei", "ZCOOL KuaiLe", sans-serif; font-size: 17.0px; font-weight: 400; letter-spacing: 1.1px; fill: {t["ink"]}; stroke: {t["ink"]}; stroke-width: 0.55; stroke-linejoin: round; paint-order: stroke; text-anchor: middle; }}
  </style>

  <!-- Material A Colophon Speech Capsule -->
  <path d="M28,16 H228 Q244,16 244,32 V47 L254,53 L244,59 V74 Q244,90 228,90 H28 Q12,90 12,74 V32 Q12,16 28,16 Z"
        fill="url(#sg-surf)" filter="url(#sg-sh)"/>
  <g clip-path="url(#sg-clip)">
    <rect x="12" y="16" width="232" height="74" fill="url(#sg-bloom)"/>
    <rect x="12" y="16" width="232" height="74" fill="url(#sg-dots)" mask="url(#sg-dotmask)"/>
  </g>
  <path d="M28,16 H228 Q244,16 244,32 V47 L254,53 L244,59 V74 Q244,90 228,90 H28 Q12,90 12,74 V32 Q12,16 28,16 Z"
        fill="none" stroke="url(#sg-rim)" stroke-width="1.1"/>
  <line x1="78" y1="16.8" x2="178" y2="16.8" stroke="url(#sg-glint)" stroke-width="1.15" stroke-linecap="round"/>

  <text x="124" y="42" class="b-sub">谢谢你路过这间小小的代码房间</text>
  <g transform="translate(215.5, 39.2)" fill="{t["sakura"]}" opacity="0.92"><path d="{HEART}"/></g>
  <text x="128" y="67.5" class="b-main">またね，下一段记忆见</text>

  <!-- Soft contact shadow grounding Nacho & Hennyano companion -->
  <ellipse cx="305" cy="95" rx="34" ry="6.5" fill="url(#sg-ground)"/>

  <!-- Three subtle pastel sparkles -->
  <g transform="translate(345, 22) scale(0.68)" fill="{t["cyan"]}">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.3s" repeatCount="indefinite"/></path>
  </g>
  <g transform="translate(263, 20) scale(0.50)" fill="{t["mint"]}">
    <path d="{SPARKLE}"><animate attributeName="opacity" values="0.25;0.92;0.25" dur="4.0s" repeatCount="indefinite"/></path>
  </g>
  <circle cx="347" cy="76" r="2.2" fill="{t["sakura"]}" opacity="0.65"/>

  <!-- Official Day cozy hug (#39) / 3AM Night paw-futon (#52) transparent companion -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -2.8;0 0" dur="3.6s"
                      calcMode="spline" keySplines="0.45 0.05 0.55 0.95;0.45 0.05 0.55 0.95" repeatCount="indefinite"/>
    <image href="{sticker_uri}" x="259" y="13" width="90" height="80" preserveAspectRatio="xMidYMid meet"/>
  </g>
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
        "index": "01 / MEMORY",
        "accent": "cyan",
        "title": "E.R.I.I",
        "subtitle": "双轨长期记忆引擎 · Agent Memory",
        "lang": "Python",
        "pill_x": 270,
        "pill_w": 62,
        "line1": "双轨长期记忆引擎，覆盖经验回想与印象整合，",
        "line2": "让 LLM Agent 在后续任务中直接复用过去经验。",
        "meta": "Agent Memory · RAG · Zero-Dependency",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="0.95" opacity="0.16">'
            '<path d="M270,74 L302,54 L334,66 M302,54 L318,28 M282,26 L302,54"/>'
            '<circle cx="270" cy="74" r="2.4" fill="{acc}"/>'
            '<circle cx="302" cy="54" r="3.1" fill="{acc}"/>'
            '<circle cx="334" cy="66" r="2.2" fill="{acc}"/>'
            '<circle cx="318" cy="28" r="2.0" fill="{acc}"/>'
            '</g>'
        ),
        "icon": (
            '<circle cx="0" cy="-6" r="2.3" stroke="{acc}"/><circle cx="-6.8" cy="4.8" r="2.1"/><circle cx="6.8" cy="4.8" r="2.1"/>'
            '<path d="M-1.4,-3.8 L-5.4,2.8 M1.4,-3.8 L5.4,2.8 M-4.5,4.8 L4.5,4.8"/>'
        ),
    },
    {
        "slug": "updatelock",
        "index": "02 / WIN32",
        "accent": "mint",
        "title": "UpdateLock",
        "subtitle": "Windows 更新守卫 · Native ACL",
        "lang": "C++",
        "pill_x": 280,
        "pill_w": 52,
        "line1": "基于原生 Win32 API 与 NTFS ACL 的更新守卫，",
        "line2": "安静暂停或恢复微信等软件自动更新，清晰可逆。",
        "meta": "Win32 API · NTFS ACL · PowerShell",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="0.95" opacity="0.16">'
            '<circle cx="330" cy="26" r="24"/>'
            '<circle cx="330" cy="26" r="40" stroke-dasharray="3.5 4"/>'
            '<circle cx="330" cy="26" r="56" opacity="0.6"/>'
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
        "index": "03 / HARNESS",
        "accent": "peri",
        "title": "DeepSeek Harness",
        "subtitle": "工程编排 & 安全门禁双插件",
        "lang": "TypeScript",
        "pill_x": 254,
        "pill_w": 78,
        "line1": "面向 AI 研发流程的控制面双插件：支持 /mission",
        "line2": "任务编排发布门禁，以及 /security 策略评估裁决。",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="0.95" opacity="0.15">'
            '<path d="M286,58 H310 V42 H338 M310,58 V74 H340"/>'
            '<circle cx="286" cy="58" r="2.1" fill="{acc}"/>'
            '<circle cx="310" cy="58" r="2.1" fill="{acc}"/>'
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
        "index": "04 / DESKTOP",
        "accent": "blush",
        "title": "Kipfel Wardrobe",
        "subtitle": "L4D2 创意工坊装扮管理工具",
        "lang": "Python",
        "pill_x": 270,
        "pill_w": 62,
        "line1": "L4D2 Kipfel 模组桌面端装扮管理工具，支持",
        "line2": "实时 3D 预览、配饰开关、染色、夜光与一键恢复。",
        "bg_art": (
            '<g stroke="{acc}" fill="none" stroke-width="0.95" opacity="0.18">'
            '<polygon points="318,42 334,51 334,69 318,78 302,69 302,51"/>'
            '<path d="M318,42 V60 M318,60 L334,51 M318,60 L302,51"/>'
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
    build_dual_banners()

    for theme in ("light", "dark"):
        plate_uri = build_nacho_art_plate_uri(theme)
        sign_uri = load_signoff_sticker_uri(theme)

        write_svg(ASSETS_DIR / f"masthead-{theme}.svg", build_masthead_svg(theme))
        write_svg(ASSETS_DIR / f"whisper-{theme}.svg", build_whisper_svg(theme))
        write_svg(ASSETS_DIR / f"sns-blog-{theme}.svg", build_sns_btn_svg(theme, "Blog", "Blog · 白龙.cn", ICON_BLOG))
        write_svg(ASSETS_DIR / f"sns-x-{theme}.svg", build_sns_btn_svg(theme, "X", "X · @Hakuryubailong", ICON_X))
        write_svg(ASSETS_DIR / f"sns-mail-{theme}.svg", build_sns_btn_svg(theme, "Mail", "Mail · bailong996633@gmail.com", ICON_MAIL))
        write_svg(ASSETS_DIR / f"profile-dossier-{theme}.svg", build_profile_dossier_svg(theme))
        write_svg(ASSETS_DIR / f"profile-nacho-{theme}.svg", build_profile_nacho_svg(theme, plate_uri))
        write_svg(ASSETS_DIR / f"sec-works-{theme}.svg", build_section_rule_svg(theme, "WORKS", "正在做的事"))
        write_svg(ASSETS_DIR / f"sec-footprint-{theme}.svg", build_section_rule_svg(theme, "FOOTPRINT", "足迹与统计"))
        for cfg in FLAGSHIP_WORKS:
            write_svg(ASSETS_DIR / f"work-{cfg['slug']}-{theme}.svg", build_work_svg(theme, cfg, is_flagship=True))
        for cfg in COMPANION_WORKS:
            write_svg(ASSETS_DIR / f"work-{cfg['slug']}-{theme}.svg", build_work_svg(theme, cfg, is_flagship=False))
        write_svg(ASSETS_DIR / f"signoff-{theme}.svg", build_signoff_svg(theme, sign_uri))


if __name__ == "__main__":
    main()
