"""Render one silent product demo from three local clips."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def probe(path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        text=True,
    ))


def duration(path):
    media = probe(path)
    video = next((s for s in media["streams"] if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), {})
    if not video:
        raise ValueError(f"No video stream: {path}")
    return float(video.get("duration", media["format"].get("duration", 0)))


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


def render(paths, captions, output, keep_both=False):
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must have an .mp4 extension.")
    if not keep_both and os.path.lexists(output):
        raise ValueError(f"Output already exists: {output}")
    for path, seconds in zip(paths, (3, 19, 3)):
        if duration(path) < seconds:
            raise ValueError(f"{path.name} must be at least {seconds} seconds long.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        shutil.copyfile(captions, work / "captions.srt")
        fit = ("scale=720:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,"
               "pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x101827,setsar=1,"
               "fps=30,format=yuv420p,setpts=PTS-STARTPTS")
        graph = ";".join(f"[{i}:v:0]trim=duration={n},{fit}[v{i}]"
                         for i, n in enumerate((3, 19, 3)))
        graph += (";[v0][v1][v2]concat=n=3:v=1:a=0,"
                  "subtitles=captions.srt:force_style='FontSize=18,MarginV=32'[out]")
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-filter_complex_threads", "1"]
        for path in paths:
            cmd += ["-i", str(path)]
        cmd += ["-filter_complex", graph, "-map", "[out]", "-an", "-c:v", "libx264",
                "-preset", "fast", "-crf", "21", "-movflags", "+faststart", "video.mp4"]
        subprocess.run(cmd, cwd=work, check=True)
        video = probe(work / "video.mp4")
        stream, = video["streams"]
        if ((stream["width"], stream["height"], stream["codec_name"]) != (720, 1280, "h264")
                or abs(float(video["format"]["duration"]) - 25) > 0.05):
            raise ValueError("Render failed the output contract.")
        return publish(work / "video.mp4", output, keep_both)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("intro", "demo", "outro", "captions", "output"):
        parser.add_argument("--" + flag, required=True, type=Path)
    parser.add_argument("--keep-both", action="store_true", help="Choose a numbered name on collision.")
    args = parser.parse_args()
    try:
        paths = [path.resolve() for path in (args.intro, args.demo, args.outro)]
        saved = render(paths, args.captions.resolve(), args.output.absolute(), args.keep_both)
        print(f"Saved: {saved}")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Render failed: {exc}\n")


if __name__ == "__main__":
    main()
