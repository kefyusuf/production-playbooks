# Short video playbook

## 1. Motion graphics

Start with [Make it move](examples/motion-graphics/README.md), a 12-second vertical typography reel. Edit the titles, colors and timing in its standalone example. No footage, accounts or API keys are required.

## 2. Captioned product demo

Produce a 25-second, silent, captioned vertical product tour. Use a local intro or generate one with [Seedance or Kling through Higgsfield](providers/higgsfield.md). The actual product behavior should come from a real screen recording.

## Try it without an account

Requires Python 3.12, FFmpeg and ffprobe on PATH. Use an FFmpeg build with libx264, libass (subtitles), drawtext, and installed fonts. The commands are for Bash (including WSL); use `python` instead of `python3` if appropriate.

From this folder:

```sh
python3 examples/make-demo.py
python3 render.py --intro work/intro.mp4 --demo work/demo.mp4 --outro work/outro.mp4 --captions examples/captions.srt --output out/demo.mp4
```

The fixture simulates a task list with a synthetic animated interface; it is not a product recording or AI output. The expected output is a 720×1280 H.264 MP4, about 25 seconds, with captions burned in. Keep the SRT and [sample share copy](examples/social-copy.txt) alongside it. The command refuses to replace an existing output. Pass `--keep-both` for names such as `demo-2.mp4`; the command prints the saved path. Use an output filesystem that supports hard links.

## Make it yours

Copy this whole folder. Update the [brief](examples/brief.md) and captions. Replace the intro, demo and outro with local clips at least 3, 19 and 3 seconds long, respectively. The recipe takes the first part of each clip, preserves aspect ratio with padding and intentionally drops all source audio. Frame the recording around the action before rendering; a full desktop may be too small on a phone. Review text readability and cuts on a phone before publishing. Nothing publishes automatically.
