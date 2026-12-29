"""Write a user-supplied text watermark to a copy of a local image."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}


def mark(source, output, label, corner="bottom-left", font_path=None):
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise ValueError("Choose a different output file; the source is never replaced.")
    fmt = FORMATS.get(output.suffix.lower())
    if not fmt:
        raise ValueError("Output must end in .png, .jpg, or .jpeg.")
    lines = [line.strip() for line in label.splitlines() if line.strip()]
    if not 1 <= len(lines) <= 3 or any(len(line) > 100 for line in lines):
        raise ValueError("Use 1–3 lines, up to 100 characters per line.")
    if not font_path and not all(line.isascii() for line in lines):
        raise ValueError("Non-ASCII text needs --font pointing to a font with those characters.")
    with Image.open(source) as original:
        if original.format not in {"PNG", "JPEG"} or getattr(original, "is_animated", False):
            raise ValueError("Use a still PNG or JPEG image.")
        if original.width * original.height > 24_000_000:
            raise ValueError("Resize the source to at most 24 megapixels.")
        photo = ImageOps.exif_transpose(original).convert("RGBA")
    photo.info.clear()
    width, height = photo.size
    short = min(photo.size)
    if short < 120:
        raise ValueError("Both image dimensions must be at least 120 pixels.")
    margin, pad = max(8, round(short * .035)), max(5, round(short * .025))
    layer = Image.new("RGBA", photo.size)
    draw = ImageDraw.Draw(layer)
    label = "\n".join(lines)
    for size in range(max(14, round(short * .045)), 7, -1):
        font = ImageFont.truetype(str(font_path), size) if font_path else ImageFont.load_default(size=size)
        spacing = max(2, size // 5)
        x0, y0, x1, y1 = draw.multiline_textbbox((0, 0), label, font=font, spacing=spacing)
        boxw, boxh = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        if boxw <= width - 2 * margin and boxh <= height - 2 * margin:
            break
    else:
        raise ValueError("Label does not fit; shorten the lines.")
    x = margin if corner.endswith("left") else width - margin - boxw
    y = margin if corner.startswith("top") else height - margin - boxh
    draw.rounded_rectangle((x, y, x + boxw, y + boxh), radius=pad // 2, fill=(15, 23, 42, 205))
    draw.multiline_text((x + pad - x0, y + pad - y0), label, font=font, fill="white", spacing=spacing)
    result = Image.alpha_composite(photo, layer)
    if fmt == "JPEG":
        base = Image.new("RGBA", result.size, "white")
        result = Image.alpha_composite(base, result).convert("RGB")
    created = False
    try:
        with output.open("xb") as handle:
            created = True
            result.save(handle, format=fmt, **({"quality": 92} if fmt == "JPEG" else {}))
    except BaseException:
        if created:
            output.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--text", action="append", required=True, help="Repeat for up to three lines.")
    parser.add_argument("--corner", default="bottom-left",
                        choices=["bottom-left", "bottom-right", "top-left", "top-right"])
    parser.add_argument("--font", type=Path, help="Local TTF/OTF/TTC font for non-ASCII text.")
    args = parser.parse_args()
    try:
        mark(args.source, args.output, "\n".join(args.text), args.corner, args.font)
    except (OSError, ValueError, Image.DecompressionBombError, UnidentifiedImageError) as error:
        parser.exit(2, f"Error: {error}\n")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
