#!/usr/bin/env python3
"""Render a 1500×500 BRIK64 research-study banner from the existing artwork.

Keeps the current visual system (gradient, dotted arcs, side icons) and
paints only the variable text and the official BRIK64 mark.

Examples:

    python brand/make_banner.py \\
        --discipline ASTROPHYSICS \\
        --title "SILENT ERRORS" \\
        --phrase "Find the errors that look like results." \\
        --output brand/banner.png
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1500, 500
CYAN = (25, 167, 194, 255)
WHITE = (255, 255, 255, 255)
SUBTITLE_GRAY = (151, 151, 157, 255)
AUTHOR_GRAY = (150, 150, 156, 255)
DISCIPLINE_COLOR = (25, 167, 194, 255)

DEFAULT_SUBTITLE = (
    "A reproducibility protocol and offline measurement harness for quantifying "
    "silent errors in AI-written scientific analysis pipelines, first applied "
    "to public TESS photometry."
)
DEFAULT_AUTHOR = (
    "Carlos J. Perez · N Research Lab · ORCID 0009-0002-7119-1812 · "
    "ub.academia.edu/CarlosPerez"
)

FONT_DIR = Path("/usr/share/fonts/truetype/sand-box/google")
INTER_TIGHT = FONT_DIR / "Inter Tight" / "InterTight-VariableFont_wght.ttf"
GEIST = FONT_DIR / "Geist" / "Geist-VariableFont_wght.ttf"
INTER = FONT_DIR / "Inter" / "Inter-VariableFont_opsz,wght.ttf"


FALLBACK_FONTS = (
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
)


def _font(path: Path, size: int, weight: int = 400) -> ImageFont.FreeTypeFont:
    chosen = path if path.is_file() else next((c for c in FALLBACK_FONTS if c.is_file()), None)
    if chosen is None:
        raise FileNotFoundError(f"Required font not found: {path}")
    font = ImageFont.truetype(str(chosen), size=size)
    if chosen != path:
        return font  # static fallback; weight axis not available
    # Inter Tight / Geist: one Weight axis. Inter: Optical size + Weight.
    if hasattr(font, "get_variation_axes") and hasattr(font, "set_variation_by_axes"):
        axes = font.get_variation_axes()
        values = []
        for axis in axes:
            name = axis.get("name") or b""
            if name in (b"Weight", b"wght"):
                values.append(weight)
            else:
                values.append(axis.get("default", 0))
        if values:
            font.set_variation_by_axes(values)
    return font


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def _erase_center(img: Image.Image, y0: int, y1: int, x0: int = 360, x1: int = 1140) -> None:
    """Fill a center band by interpolating the left and right margins (keeps the gradient)."""
    px = img.load()
    left_x, right_x = max(0, x0 - 40), min(img.width - 1, x1 + 40)
    for y in range(max(0, y0), min(img.height, y1)):
        left = px[left_x, y]
        right = px[right_x, y]
        span = max(1, right_x - left_x)
        for x in range(x0, x1):
            t = (x - left_x) / span
            px[x, y] = tuple(int(round((1 - t) * left[i] + t * right[i])) for i in range(4))


def _draw_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    *,
    tracking: int = 0,
) -> int:
    """Draw centered text; tracking is extra pixels between glyphs. Returns text height."""
    if tracking <= 0:
        w, h = _text_size(draw, text, font)
        draw.text(((WIDTH - w) // 2, y), text, font=font, fill=fill)
        return h
    # Manual tracking
    widths = []
    max_h = 0
    for ch in text:
        cw, chh = _text_size(draw, ch, font)
        widths.append(cw)
        max_h = max(max_h, chh)
    total = sum(widths) + tracking * (len(text) - 1)
    x = (WIDTH - total) // 2
    for ch, cw in zip(text, widths, strict=True):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return max_h


def _draw_title(draw: ImageDraw.ImageDraw, title: str, y: int, font: ImageFont.ImageFont) -> int:
    """Draw a two-word title with the last word in cyan; otherwise all white."""
    parts = title.split()
    if len(parts) >= 2:
        left = " ".join(parts[:-1]) + " "
        right = parts[-1]
        lw, lh = _text_size(draw, left, font)
        rw, rh = _text_size(draw, right, font)
        h = max(lh, rh)
        x = (WIDTH - (lw + rw)) // 2
        draw.text((x, y), left, font=font, fill=WHITE)
        draw.text((x + lw, y), right, font=font, fill=CYAN)
        return h
    return _draw_centered(draw, title, y, font, WHITE)


def _wrap_subtitle(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        trial = " ".join(current + [word])
        tw, _ = _text_size(draw, trial, font)
        if current and tw > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines or [text]


def _load_logo(logo_path: Path, width_px: int) -> Image.Image:
    """Load an official mark. SVG is rasterized with rsvg-convert (no recolor)."""
    if logo_path.suffix.lower() == ".svg":
        import subprocess
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            out = Path(tmp.name)
        try:
            subprocess.run(
                ["rsvg-convert", "-w", str(width_px), "--format", "png", "-o", str(out), str(logo_path)],
                check=True,
            )
            logo = Image.open(out).convert("RGBA")
        finally:
            out.unlink(missing_ok=True)
        return logo
    logo = Image.open(logo_path).convert("RGBA")
    ratio = width_px / logo.width
    size = (max(1, int(logo.width * ratio)), max(1, int(logo.height * ratio)))
    return logo.resize(size, Image.Resampling.LANCZOS)


def _place_logo(base: Image.Image, logo_path: Path, cy_bottom: int, width_px: int) -> int:
    """Paste the official logo, small and centered. Returns the top y of the paste."""
    logo = _load_logo(logo_path, width_px)
    x = (WIDTH - logo.width) // 2
    y = cy_bottom - logo.height
    base.alpha_composite(logo, (x, y))
    return y


def render(
    *,
    base_path: Path,
    logo_path: Path,
    output_path: Path,
    discipline: str,
    title: str,
    phrase: str,
    subtitle: str,
    author: str,
    logo_width: int = 200,
) -> Image.Image:
    img = Image.open(base_path).convert("RGBA")
    if img.size != (WIDTH, HEIGHT):
        raise SystemExit(f"Base banner must be {WIDTH}×{HEIGHT}, got {img.size}")

    # Clear existing typography in the center column; keep side icons and arcs.
    _erase_center(img, 60, 150)   # title (+ room for discipline)
    _erase_center(img, 175, 280)  # slogan + subtitle
    _erase_center(img, 390, 498, x0=400, x1=1100)  # footer (old lab line)

    draw = ImageDraw.Draw(img)
    font_disc = _font(INTER_TIGHT, 13, 600)
    font_title = _font(INTER_TIGHT, 40, 700)
    font_phrase = _font(INTER_TIGHT, 36, 700)
    font_sub = _font(INTER_TIGHT, 17, 400)
    font_author = _font(INTER_TIGHT, 13, 400)

    # Discipline kicker
    disc = discipline.strip().upper()
    _draw_centered(draw, disc, 72, font_disc, DISCIPLINE_COLOR, tracking=4)

    # Title
    _draw_title(draw, title.strip().upper(), 100, font_title)

    # Phrase / slogan
    phrase = phrase.strip()
    pw, ph = _text_size(draw, phrase, font_phrase)
    # Shrink slightly if the phrase would collide with the side icons (~x 280–1220).
    if pw > 920:
        font_phrase = _font(INTER_TIGHT, 32, 700)
        pw, ph = _text_size(draw, phrase, font_phrase)
    _draw_centered(draw, phrase, 188, font_phrase, WHITE)

    # Subtitle, wrapped to two lines when needed
    lines = _wrap_subtitle(draw, subtitle.strip(), font_sub, 900)
    y_sub = 236
    for line in lines:
        h = _draw_centered(draw, line, y_sub, font_sub, SUBTITLE_GRAY)
        y_sub += h + 4

    # Official logo, small, above the author line
    logo_bottom = 448
    _place_logo(img, logo_path, logo_bottom, logo_width)

    # Author line (UB appears only as the Academia host in the URL, never as an affiliation)
    _draw_centered(draw, author.strip(), 458, font_author, AUTHOR_GRAY)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "PNG")
    return img


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render a 1500×500 research banner from the official artwork system."
    )
    parser.add_argument("--discipline", required=True, help="Discipline label, e.g. ASTROPHYSICS")
    parser.add_argument("--title", required=True, help="Banner title, e.g. 'SILENT ERRORS'")
    parser.add_argument(
        "--phrase",
        required=True,
        help="Slogan / one-line phrase under the title",
    )
    parser.add_argument(
        "--subtitle",
        default=DEFAULT_SUBTITLE,
        help="Longer description under the phrase (wrapped as needed)",
    )
    parser.add_argument("--author", default=DEFAULT_AUTHOR, help="Author / lab / ORCID / Academia line")
    parser.add_argument(
        "--base",
        type=Path,
        default=Path("brand/banner.png"),
        help="Existing 1500×500 artwork to reuse (icons, gradient, arcs)",
    )
    parser.add_argument(
        "--logo",
        type=Path,
        default=Path("assets/brik64-logo-horizontal-white.svg"),
        help="Official BRIK64 horizontal mark (white BRIK, blue 64, alpha; copied verbatim, never recoloured)",
    )
    parser.add_argument("--output", type=Path, default=Path("brand/banner.png"))
    parser.add_argument("--logo-width", type=int, default=200, help="Logo display width in pixels (horizontal mark)")
    args = parser.parse_args(argv)

    if not args.base.is_file():
        print(f"error: base artwork not found: {args.base}", file=sys.stderr)
        return 2
    if not args.logo.is_file():
        print(f"error: official logo not found: {args.logo}", file=sys.stderr)
        return 2

    render(
        base_path=args.base,
        logo_path=args.logo,
        output_path=args.output,
        discipline=args.discipline,
        title=args.title,
        phrase=args.phrase,
        subtitle=args.subtitle,
        author=args.author,
        logo_width=args.logo_width,
    )
    print(f"wrote {args.output} ({WIDTH}×{HEIGHT})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
