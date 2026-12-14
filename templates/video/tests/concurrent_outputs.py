"""Exercise both CLIs with two real renders reaching publication together."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from shutil import copyfile
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = """
import os, runpy, sys, time
from pathlib import Path
marker, peer, script, *args = sys.argv[1:]
rename, link = Path.rename, os.link
waited = False
def rendezvous():
    global waited
    if waited:
        return
    waited = True
    Path(marker).touch()
    deadline = time.monotonic() + 90
    while not Path(peer).exists():
        if time.monotonic() > deadline:
            raise TimeoutError("Peer never reached MP4 publication")
        time.sleep(0.01)
def sync_rename(source, destination):
    rendezvous()
    return rename(source, destination)
def sync_link(source, destination, *args, **kwargs):
    rendezvous()
    return link(source, destination, *args, **kwargs)
Path.rename, os.link = sync_rename, sync_link
sys.argv = [script, *args]
runpy.run_path(script, run_name="__main__")
"""


def exercise(root, name, command, duration, keep):
    folder = root / (name + ("-both" if keep else "-single"))
    folder.mkdir()
    output = folder / "demo.mp4"
    args = [*map(str, command), "--output", str(output)]
    if keep:
        args.append("--keep-both")
    markers = [str(folder / f"ready-{i}") for i in range(2)]

    def launch(i):
        return subprocess.run(
            [sys.executable, "-c", WRAPPER, markers[i], markers[1-i], *args],
            capture_output=True, text=True, timeout=120,
        )

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(launch, range(2)))
    wanted = ["demo-2.mp4", "demo.mp4"] if keep else ["demo.mp4"]
    codes = [0, 0] if keep else [0, 1]
    assert sorted(r.returncode for r in results) == codes, [
        (r.returncode, r.stdout, r.stderr) for r in results
    ]
    assert sorted(p.name for p in folder.glob("*.mp4")) == wanted
    if not keep:
        assert "already exists" in next(r.stderr for r in results if r.returncode)
    else:
        assert all(any(str(folder / p) in r.stdout for r in results) for p in wanted)
    for path in folder.glob("*.mp4"):
        raw = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_name,width,height:format=duration", "-of", "json", str(path)],
            text=True,
        )
        probe = json.loads(raw)
        assert probe["streams"] == [{"codec_name": "h264", "width": 720, "height": 1280}]
        assert abs(float(probe["format"]["duration"]) - duration) < 0.06
    print(f"Passed {name}: {'keep both' if keep else 'reject collision'}", flush=True)


if __name__ == "__main__":
    font = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "examples").mkdir()
        fixture = root / "examples/make-demo.py"
        copyfile(ROOT / "examples/make-demo.py", fixture)
        subprocess.run([sys.executable, str(fixture)], cwd=root, check=True)
        for keep in (False, True):
            exercise(root, "product", [ROOT / "render.py", "--intro", root / "work/intro.mp4",
                     "--demo", root / "work/demo.mp4", "--outro", root / "work/outro.mp4",
                     "--captions", ROOT / "examples/captions.srt"], 25, keep)
            exercise(root, "motion", [ROOT / "examples/motion-graphics/render-motion.py",
                     "--font", font], 12, keep)
