"""PII redaction and screenshot framing utilities for PrivacyScope."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def blur_regions(
    input_path: Path,
    output_path: Path,
    boxes_norm: Iterable[tuple[float, float, float, float]],
    radius: int = 24,
    label_text: str | None = "PII REDACTED",
) -> Path:
    """Blur normalized bounding boxes [(x1, y1, x2, y2), ...] in [0, 1] coordinates.

    Saves a clean redacted PNG to output_path without modifying the original file.
    """
    img = Image.open(input_path).convert("RGB")
    w, h = img.size

    for x1n, y1n, x2n, y2n in boxes_norm:
        box = (
            max(0, int(x1n * w)),
            max(0, int(y1n * h)),
            min(w, int(x2n * w)),
            min(h, int(y2n * h)),
        )
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        crop = img.crop(box).filter(ImageFilter.GaussianBlur(radius=radius))
        # Add subtle dark tint so redaction is unmistakably clear in academic print
        overlay = Image.new("RGB", crop.size, (20, 24, 32))
        blended = Image.blend(crop, overlay, alpha=0.35)
        img.paste(blended, box)

        draw = ImageDraw.Draw(img)
        draw.rectangle(box, outline=(220, 53, 69), width=3)
        if label_text and (box[3] - box[1]) >= 28:
            font = ImageFont.load_default()
            draw.text((box[0] + 8, box[1] + 6), label_text, fill=(255, 255, 255), font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG", optimize=True)
    return output_path


def make_side_by_side_panel(
    left_path: Path,
    right_path: Path,
    output_path: Path,
    left_title: str,
    right_title: str,
    target_height: int = 900,
) -> Path:
    """Combine two redacted phone screenshots cleanly side-by-side with headers."""
    left = Image.open(left_path).convert("RGB")
    right = Image.open(right_path).convert("RGB")

    def resize_to_h(im: Image.Image, h: int) -> Image.Image:
        ratio = h / im.height
        return im.resize((int(im.width * ratio), h), Image.Resampling.LANCZOS)

    left_r = resize_to_h(left, target_height)
    right_r = resize_to_h(right, target_height)

    pad = 24
    header_h = 48
    canvas_w = left_r.width + right_r.width + pad * 3
    canvas_h = target_height + header_h + pad * 2

    canvas = Image.new("RGB", (canvas_w, canvas_h), (248, 250, 252))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    draw.text((pad, pad + 10), left_title, fill=(15, 23, 42), font=font)
    draw.text((pad * 2 + left_r.width, pad + 10), right_title, fill=(15, 23, 42), font=font)

    canvas.paste(left_r, (pad, pad + header_h))
    canvas.paste(right_r, (pad * 2 + left_r.width, pad + header_h))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG", optimize=True)
    return output_path
