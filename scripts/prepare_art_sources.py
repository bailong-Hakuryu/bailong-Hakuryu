#!/usr/bin/env python3
"""Extract curated Nachoneko source artworks into scripts/art_sources/ and test Day/3AM plates."""

from __future__ import annotations

from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

RAW_DIR = Path("图片素材")
ART_DIR = Path("scripts/art_sources")


def crop_to_ratio(im: Image.Image, x0_f: float, y0_f: float, x1_f: float, target_w: int, target_h: int) -> Image.Image:
    """Crop starting at (x0_f, y0_f) with width (x1_f - x0_f), computing y1 from target aspect ratio."""
    w, h = im.size
    x0 = int(round(w * x0_f))
    x1 = int(round(w * x1_f))
    crop_w = x1 - x0
    crop_h = int(round(crop_w * (target_h / target_w)))
    y0 = int(round(h * y0_f))
    y1 = y0 + crop_h
    if y1 > h:
        y1 = h
        y0 = max(0, y1 - crop_h)
    return im.crop((x0, y0, x1, y1)).resize((target_w, target_h), Image.Resampling.LANCZOS)


def add_film_grain(rgb: Image.Image, sigma: float = 3.2, seed: int = 42) -> Image.Image:
    """Add whisper-subtle monochromatic photographic print grain."""
    arr = np.asarray(rgb, dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    out = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def grade_night_studio(rgb: Image.Image, strength: float = 1.0, vignette: float = 0.24) -> Image.Image:
    """3 AM moonlit obsidian grading: rolls off glaring pale whites into cool indigo while preserving cyan eyes & pastel accents."""
    arr = np.asarray(rgb, dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]

    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = np.where(maxc > 1e-5, (maxc - minc) / (maxc + 1e-5), 0.0)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Detect saturated cyan/blue/pastel accents (eyes, rainbow mask) to preserve luminosity
    cyan_glow = np.clip((b - r * 0.72) * 2.2, 0.0, 1.0) * np.clip(sat * 2.4, 0.0, 1.0)
    vivid = np.clip(sat * 1.9, 0.0, 1.0)
    keep = np.clip(np.maximum(cyan_glow * 1.15, vivid * 0.65), 0.0, 0.92)

    # Moonlit studio shift: cool deep indigo tint & gentle highlight rolloff on neutral/pale areas
    darken = 1.0 - (0.34 * strength) * (1.0 - keep * 0.78)
    nr = r * darken * (1.0 - 0.12 * strength * (1.0 - keep))
    ng = g * darken * (1.0 - 0.04 * strength * (1.0 - keep))
    nb = b * darken * (1.0 + 0.07 * strength * (1.0 - keep))

    # Subtle cyan eye & rainbow luminance lift
    nr = nr + cyan_glow * 0.02 * strength
    ng = ng + cyan_glow * 0.07 * strength
    nb = nb + cyan_glow * 0.09 * strength

    # Soft studio midnight tint in deep/pale sky washes
    pale_sky = np.clip((lum - 0.72) * 2.8, 0.0, 1.0) * (1.0 - sat * 1.6).clip(0.0, 1.0)
    nr = nr * (1.0 - 0.30 * strength * pale_sky) + 0.08 * strength * pale_sky
    ng = ng * (1.0 - 0.24 * strength * pale_sky) + 0.13 * strength * pale_sky
    nb = nb * (1.0 - 0.14 * strength * pale_sky) + 0.21 * strength * pale_sky

    out = np.stack([nr, ng, nb], axis=-1)

    # Gentle radial vignette melting outer edges toward #0D1117
    if vignette > 0:
        h, w = lum.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / max(w - 1, 1) - 0.5) * 2.0
        ny = (yy / max(h - 1, 1) - 0.45) * 2.0
        dist = np.sqrt(nx * nx + ny * ny)
        vig = 1.0 - vignette * np.clip((dist - 0.58) / 0.85, 0.0, 1.0) ** 1.7
        out = out * vig[..., None] + np.array([0.051, 0.067, 0.090], dtype=np.float32) * (1.0 - vig[..., None])

    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def grade_sticker_night(rgba: Image.Image) -> Image.Image:
    """Gentle night-lamp ambient tint for Dark-mode transparent sticker so white futon sits naturally on #0D1117."""
    rgb = rgba.convert("RGB")
    alpha = rgba.getchannel("A")
    graded = grade_night_studio(rgb, strength=0.48, vignette=0.0)
    out = graded.convert("RGBA")
    out.putalpha(alpha)
    return out


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    # 1. High-res Day & Night portrait crops (2x Retina 672x580 -> matches 336x290 SVG plate!)
    # Positioned so ears, eyes, chin & collar sit cleanly in upper 62% above the frosted bio glass sheet.
    day_src = Image.open(RAW_DIR / "95639429_p0.png").convert("RGB")
    day_crop = crop_to_ratio(day_src, 0.07, 0.005, 0.93, 672, 580)
    day_crop.save(ART_DIR / "nacho-day-plate.png", optimize=True)

    night_src = Image.open(RAW_DIR / "95074685_p0.png").convert("RGB")
    night_crop = crop_to_ratio(night_src, 0.04, 0.068, 0.95, 672, 580)
    night_crop.save(ART_DIR / "nacho-night-plate.png", optimize=True)

    # 2. Curated signoff transparent stickers (#39 Day cozy hug + #52 Night paw-futon sleep)
    s_day = Image.open(RAW_DIR / "表情Nachoneko!" / "sticker (12).png").convert("RGBA")
    s_day.save(ART_DIR / "signoff-day.png", optimize=True)

    s_night = Image.open(RAW_DIR / "表情Nachoneko!" / "sticker (3).png").convert("RGBA")
    s_night.save(ART_DIR / "signoff-night.png", optimize=True)

    for p in sorted(ART_DIR.glob("*.png")):
        im = Image.open(p)
        print(f"SAVED {p}: {im.size} {im.mode} ({p.stat().st_size // 1024} KB)")

    # Quick side-by-side visual proof of Day vs 3AM Night portrait crops & banner grading into scratch/
    scratch = Path(r"C:\Users\ROG\.gemini\antigravity\brain\3cf56204-5835-4ce0-9520-1c917fb58f33\scratch")
    night_graded = add_film_grain(grade_night_studio(night_crop, strength=0.88, vignette=0.22), sigma=3.0)
    day_graded = add_film_grain(ImageEnhance.Brightness(day_crop).enhance(1.03), sigma=2.4)

    proof = Image.new("RGB", (672 * 2 + 24, 580 + 24), (24, 32, 44))
    proof.paste(day_graded, (8, 12))
    proof.paste(night_graded, (672 + 16, 12))
    proof.save(scratch / "plates-proof.png")

    b_src = Image.open(Path("assets/banner.jpg")).convert("RGB")
    b_day = add_film_grain(ImageEnhance.Brightness(b_src).enhance(1.04), sigma=2.2)
    b_night = add_film_grain(grade_night_studio(b_src, strength=0.78, vignette=0.28), sigma=2.8)
    b_proof = Image.new("RGB", (1200, 480 * 2 + 20), (13, 17, 23))
    b_proof.paste(b_day, (0, 0))
    b_proof.paste(b_night, (0, 480 + 20))
    b_proof.save(scratch / "banners-proof.png")
    print("PROOFS SAVED")


if __name__ == "__main__":
    main()
