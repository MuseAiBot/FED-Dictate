"""Regenerate every FED Dictate icon and README image.

Run from the repository root:
    python scripts/make_icons.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

NAVY = (8, 12, 38, 255)
VIOLET = (124, 58, 237, 255)
CYAN = (34, 211, 238, 255)
WHITE = (248, 250, 252, 255)
GOLD = (250, 204, 21, 255)
RED = (220, 38, 38, 255)


def font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def gradient(size: int) -> Image.Image:
    image = Image.new("RGBA", (size, size), NAVY)
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / max(1, (size - 1) * 2)
            pixels[x, y] = tuple(
                int(NAVY[i] + (VIOLET[i] - NAVY[i]) * t) for i in range(3)
            ) + (255,)
    return image


def draw_mark(size: int, state: str = "idle") -> Image.Image:
    scale = size / 1024
    image = gradient(size)
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    radius = int(210 * scale)
    mask_draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rounded.paste(image, (0, 0), mask)
    image = rounded
    draw = ImageDraw.Draw(image, "RGBA")

    # Outer energy ring.
    ring = int(42 * scale)
    draw.rounded_rectangle(
        (ring, ring, size - ring, size - ring),
        radius=int(180 * scale),
        outline=CYAN,
        width=max(2, int(18 * scale)),
    )

    # Microphone capsule.
    mic_w, mic_h = 250 * scale, 430 * scale
    cx, top = size / 2, 190 * scale
    draw.rounded_rectangle(
        (cx - mic_w / 2, top, cx + mic_w / 2, top + mic_h),
        radius=int(mic_w / 2),
        fill=WHITE,
    )
    draw.rounded_rectangle(
        (cx - mic_w / 2 + 34 * scale, top + 34 * scale, cx + mic_w / 2 - 34 * scale, top + mic_h - 34 * scale),
        radius=max(1, int((mic_w - 68 * scale) / 2) - 1),
        fill=NAVY,
    )
    # Sound bars inside the microphone.
    heights = [120, 220, 310, 220, 120]
    bar_w = 26 * scale
    gap = 18 * scale
    total = len(heights) * bar_w + (len(heights) - 1) * gap
    start_x = cx - total / 2
    center_y = top + mic_h / 2
    colors = [CYAN, CYAN, GOLD, CYAN, CYAN]
    if state == "recording":
        colors = [RED, RED, WHITE, RED, RED]
    elif state == "processing":
        colors = [GOLD, GOLD, WHITE, GOLD, GOLD]
    for index, height in enumerate(heights):
        x = start_x + index * (bar_w + gap)
        draw.rounded_rectangle(
            (x, center_y - height * scale / 2, x + bar_w, center_y + height * scale / 2),
            radius=int(bar_w / 2),
            fill=colors[index],
        )

    # Microphone cradle and stand.
    draw.arc(
        (cx - 245 * scale, 350 * scale, cx + 245 * scale, 790 * scale),
        start=15,
        end=165,
        fill=CYAN,
        width=max(2, int(42 * scale)),
    )
    draw.line((cx, 735 * scale, cx, 845 * scale), fill=CYAN, width=max(2, int(42 * scale)))
    draw.line((cx - 150 * scale, 845 * scale, cx + 150 * scale, 845 * scale), fill=CYAN, width=max(2, int(42 * scale)))

    # Status dot.
    dot_color = RED if state == "recording" else GOLD if state == "processing" else CYAN
    dot_r = 52 * scale
    dot_cx, dot_cy = 805 * scale, 215 * scale
    draw.ellipse((dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r), fill=dot_color, outline=WHITE, width=max(2, int(14 * scale)))
    return image


def make_hero(icon: Image.Image) -> Image.Image:
    width, height = 1280, 640
    hero = Image.new("RGBA", (width, height), NAVY)
    draw = ImageDraw.Draw(hero, "RGBA")
    for x in range(width):
        t = x / width
        color = tuple(int(NAVY[i] + (VIOLET[i] - NAVY[i]) * t * 0.75) for i in range(3)) + (255,)
        draw.line((x, 0, x, height), fill=color)
    # Waveform backdrop, composited so its alpha actually blends.
    waveform = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    waveform_draw = ImageDraw.Draw(waveform, "RGBA")
    for index in range(42):
        x = 620 + index * 16
        wave = abs(math.sin(index * 0.55)) * 150 + 24
        waveform_draw.rounded_rectangle(
            (x, 320 - wave, x + 7, 320 + wave),
            radius=4,
            fill=(34, 211, 238, 34),
        )
    hero.alpha_composite(waveform)
    hero.alpha_composite(icon.resize((430, 430)), (70, 105))
    draw = ImageDraw.Draw(hero, "RGBA")
    draw.text((545, 150), "FED DICTATE", font=font(82), fill=WHITE)
    draw.text((550, 255), "Talk anywhere.", font=font(44), fill=CYAN)
    draw.text((550, 320), "Local Whisper. No cloud.", font=font(36, bold=False), fill=WHITE)
    draw.text((550, 375), "No account. No rate limit.", font=font(36, bold=False), fill=WHITE)
    draw.rounded_rectangle((550, 455, 1015, 525), radius=35, fill=VIOLET)
    draw.text((585, 472), "CTRL + ALT + SPACE", font=font(30), fill=WHITE)
    return hero


def main() -> None:
    icon = draw_mark(1024, "idle")
    icon.save(ASSETS / "icon.png")
    icon.save(
        ASSETS / "icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    try:
        icon.save(ASSETS / "icon.icns")
    except Exception:
        pass
    # Browser favicons: root copy for GitHub Pages plus assets copies.
    favicon_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)]
    icon.save(ASSETS / "favicon.ico", sizes=favicon_sizes)
    icon.save(ROOT / "favicon.ico", sizes=favicon_sizes)
    icon.resize((32, 32)).save(ASSETS / "favicon-32x32.png")
    icon.resize((16, 16)).save(ASSETS / "favicon-16x16.png")
    icon.resize((180, 180)).save(ASSETS / "apple-touch-icon.png")
    for state in ("idle", "recording", "processing"):
        draw_mark(256, state).save(ASSETS / f"tray-{state}.png")
    hero = make_hero(icon)
    hero.save(ASSETS / "hero.png")
    hero.resize((1280, 640)).save(ASSETS / "social-preview.png")
    # A soft shadow version is handy for README and store listings.
    shadow = Image.new("RGBA", (1100, 1100), (0, 0, 0, 0))
    blurred = icon.resize((900, 900)).filter(ImageFilter.GaussianBlur(24))
    shadow.alpha_composite(blurred, (100, 130))
    shadow.alpha_composite(icon.resize((900, 900)), (100, 80))
    shadow.save(ASSETS / "icon-shadow.png")
    print("Icons written to", ASSETS)


if __name__ == "__main__":
    main()
