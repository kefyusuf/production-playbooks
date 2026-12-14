"""Render a three-beat typography reel from editable geometric layers."""
import argparse
import math
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 30
SCENE_SECONDS = 4
SCENES = (
    ("01   /   THE SPARK", ("ONE", "IDEA."), "#10182f", "#f5f4ff", "#e4ff67"),
    ("02   /   THE PATTERN", ("GIVE IT", "RHYTHM."), "#e4ff67", "#15202b", "#f9ffca"),
    ("03   /   THE RELEASE", ("MAKE IT", "MOVE."), "#4534af", "#f5f4ff", "#9ef9ee"),
)


def unit(x):
    return max(0.0, min(1.0, x))


def ease(x):
    return 1 - (1 - unit(x)) ** 3


def font(path, size):
    return ImageFont.truetype(str(path), size)


def headline(draw, path, words, color, t):
    for i, word in enumerate(words):
        size = 136
        while size > 24 and draw.textlength(word, font=font(path, size)) > 576:
            size -= 3
        progress = ease((t - 0.36 - i * 0.22) / 0.82)
        if progress:
            draw.text((72 + (1-progress)*W, 680 + i*140), word, fill=color, font=font(path, size),
                      anchor="lt", stroke_width=0)


def orbit(draw, cx, cy, radius, t, color):
    for offset, width in ((0, 3), (38, 2), (76, 2)):
        r = radius + offset
        draw.ellipse((cx-r, cy-r, cx+r, cy+r), outline=color, width=width)
    angle = t * 1.9 - 2
    r = radius + 38
    x, y = cx + math.cos(angle)*r, cy + math.sin(angle)*r
    draw.ellipse((x-14, y-14, x+14, y+14), fill=color)


def frame(number, path):
    scene, local = divmod(number, SCENE_SECONDS * FPS)
    t = local / FPS
    kicker, words, bg, fg, accent = SCENES[scene]
    image = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(image)
    for y in range(164, 1130, 38):
        for x in range(72, 650, 38):
            draw.ellipse((x, y, x+2, y+2), fill=fg)
    draw.rectangle((72, 595, 648, 1016), fill=bg)
    if scene == 0:
        orbit(draw, 415, 345, 98 + 35*ease(t/1.15), t, accent)
    elif scene == 1:
        for i in range(5):
            slide = ease((t-0.25-i*0.13)/1.0)
            x = -260 + slide*(334+i*105) + 14*math.sin(t*4-i*0.8)
            draw.polygon(((x, 510), (x+78, 510), (x+247, 230), (x+169, 230)),
                         fill=fg if i % 2 == 0 else accent)
    else:
        orbit(draw, 365, 365, 97 + 43*ease(t/1.4), t * 1.45, accent)
        k = 30+78*ease(t/1.5)
        draw.polygon(((365, 365-k), (365+k, 365), (365, 365+k), (365-k, 365)),
                     outline=fg, width=3)
    draw.line((72, 116, 648, 116), fill=fg, width=2)
    draw.text((72, 144), kicker, fill=fg, font=font(path, 24), anchor="lt")
    headline(draw, path, words, fg, t)
    draw.line((72, 1102, 648, 1102), fill=fg, width=2)
    for i in range(len(SCENES)):
        left = 72 + i*195
        draw.rectangle((left, 1130, left+185, 1136), outline=fg)
        progress = 1 if i < scene else unit(t/SCENE_SECONDS) if i == scene else 0
        if progress:
            draw.rectangle((left, 1130, left+185*progress, 1136), fill=fg)
    # At the cut, the old scene already filled the screen with the next color.
    if scene > 0 and t < 0.27:
        draw.rectangle((W*ease(t/0.27), 0, W, H), fill=bg)
    if scene < len(SCENES)-1 and t > 3.61:
        draw.rectangle((0, 0, W*ease((t-3.61)/0.36), H), fill=SCENES[scene+1][2])
    return image


def publish(pending, output, keep_both):
    """Make a complete MP4 visible without replacing any existing entry."""
    candidate = output
    number = 2
    while True:
        try:
            os.link(pending, candidate)
        except FileExistsError as exc:
            if not keep_both:
                raise ValueError(f"Output already exists: {candidate}") from exc
            candidate = output.with_name(f"{output.stem}-{number}{output.suffix}")
            number += 1
        except OSError as exc:
            raise ValueError(f"Cannot safely publish {candidate}; use a filesystem that supports hard links: {exc}") from exc
        else:
            return candidate


def render(path, output, keep_both=False):
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must have an .mp4 extension.")
    if not keep_both and os.path.lexists(output):
        raise ValueError(f"Output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        pending = Path(scratch) / "reel.mp4"
        with subprocess.Popen(
            ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
             "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "pipe:0",
             "-an", "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(pending)],
            stdin=subprocess.PIPE,
        ) as proc:
            for number in range(len(SCENES)*SCENE_SECONDS*FPS):
                proc.stdin.write(frame(number, path).tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg failed.")
        return publish(pending, output, keep_both)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--keep-both", action="store_true", help="Choose a numbered name on collision.")
    args = parser.parse_args()
    try:
        saved = render(args.font, args.output.absolute(), args.keep_both)
        print(f"Saved: {saved}")
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Render failed: {exc}\n")
