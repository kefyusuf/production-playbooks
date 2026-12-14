"""Generate a synthetic motion demo with FFmpeg; no screen recording or API."""
from pathlib import Path
import subprocess
import sys

WORK = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else Path(__file__).resolve().parents[1] / "work"
WORK.mkdir(parents=True, exist_ok=True)
WHITE, INK, BLUE, MUTED, GREEN = "0xf6f8ff", "0x14223a", "0x6ee1ff", "0x9db2ce", "0x75f1bc"


def text(label, x, y, size, color=WHITE, when="1", alpha="1"):
    return (f"drawtext=text='{label}':x='{x}':y='{y}':fontsize={size}:"
            f"fontcolor={color}:enable='{when}':alpha='{alpha}'")


def box(x, y, w, h, color, when="1"):
    return f"drawbox=x={x}:y={y}:w={w}:h={h}:color={color}:t=fill:enable='{when}'"


def clip(name, duration, filters):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi",
         "-i", f"color=c=0x101827:s=720x720:r=30:d={duration}", "-vf", ",".join(filters),
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", str(WORK / f"{name}.mp4")],
        check=True,
    )


clip("intro", 3, [
    box(58, 80, 604, 2, "0x334861"),
    text("TINY TASKS", 58, 110, 24, BLUE, alpha="clip(t*3,0,1)"),
    text("Done looks", 58, "250+66*(1-clip(t*2,0,1))^3", 82, alpha="clip(t*3,0,1)"),
    text("like this.", 58, "354+66*(1-clip((t-0.22)*2,0,1))^3", 82, BLUE,
         alpha="clip((t-0.22)*3,0,1)"),
    text("PRODUCT TOUR  /  01", 58, 590, 24, MUTED, alpha="clip((t-0.7)*3,0,1)"),
])

ui = [
    box(46, 51, 628, 620, "0x203550"), box(48, 53, 624, 616, INK),
    text("WORKSPACE", 82, 93, 20, BLUE),
    text("My tasks", 82, 130, 55),
    box(80, 219, 443, 64, "0x263b57"), box(534, 219, 103, 64, BLUE),
    text("Add", 560, 239, 29, INK),
    text("New task", 107, 238, 29, MUTED, "lt(t,1.7)+gte(t,4.7)"),
    text("Read", 107, 238, 29, WHITE, "between(t,1.7,2.35)"),
    text("Read a", 107, 238, 29, WHITE, "between(t,2.36,2.95)"),
    text("Read a chapter", 107, 238, 29, WHITE, "between(t,2.96,4.69)"),
    box(80, 325, 80, 44, BLUE, "lt(t,15.5)"),
    text("All", 108, 336, 23, INK, "lt(t,15.5)"),
    text("All", 108, 336, 23, MUTED, "gte(t,15.5)"),
    box(171, 325, 117, 44, BLUE, "gte(t,15.5)"),
    text("Done", 199, 336, 23, MUTED, "lt(t,15.5)"),
    text("Done", 199, 336, 23, INK, "gte(t,15.5)"),
    box(80, 390, 557, 74, "0x2a405e", "gte(t,4.7)"),
    text("[ ]", 106, 412, 27, MUTED, "between(t,4.7,9.49)"),
    text("[x]", 106, 412, 27, GREEN, "gte(t,9.5)"),
    text("Read a chapter", "172+38*(1-clip((t-4.7)*2,0,1))^3", 411, 30,
         WHITE, "gte(t,4.7)", "clip((t-4.7)*3,0,1)"),
    box(80, 479, 557, 74, "0x263b57", "lt(t,15.5)"),
    text("[ ]", 106, 501, 27, MUTED, "lt(t,15.5)"),
    text("Plan the week", 172, 500, 30, WHITE, "lt(t,15.5)"),
    text("1 completed task", 82, 587, 25, GREEN, "gte(t,15.5)",
         "clip((t-15.5)*2,0,1)"),
]
for start, end, x, y, dx, dy in [
    (3.6, 5.3, 450, 320, 116, -75),
    (7.9, 10.2, 286, 550, -166, -133),
    (13.8, 16.3, 414, 452, -186, -112),
]:
    travel = f"clip((t-{start})/0.9,0,1)"
    ui.append(text("o", f"{x}+({dx})*{travel}", f"{y}+({dy})*{travel}", 32, BLUE,
                   f"between(t,{start},{end})", f"clip(({end}-t)*4,0,1)"))

clip("demo", 19, ui)
clip("outro", 3, [
    text("Small steps.", 58, "244+44*(1-clip(t*2,0,1))^3", 68, alpha="clip(t*3,0,1)"),
    text("Clear progress.", 58, "336+44*(1-clip((t-0.2)*2,0,1))^3", 68, GREEN,
         alpha="clip((t-0.2)*3,0,1)"),
    text("TINY TASKS  /  PRODUCT TOUR", 58, 549, 23, MUTED),
])
