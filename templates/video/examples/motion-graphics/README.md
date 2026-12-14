# Motion graphics: make it move

An editable 12-second vertical typography reel with animated geometry, eased text reveals, and directional wipes. No footage, accounts, or generated media are needed.

## Render

Use Python 3.12 with Pillow, FFmpeg with libx264, and a bold TrueType font such as DejaVu Sans Bold. Copy this folder to use the example independently. Run from the folder:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install Pillow
python render-motion.py --font /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf --output motion-graphics.mp4
```

If your font lives elsewhere, pass its actual path. In PowerShell the venv launcher is `.venv\Scripts\python.exe`; the rest of the arguments are the same. The rendering example was verified on Linux, not native Windows.

Output: silent, 720×1280 pixels, 30 fps, 12 seconds, H.264. An existing output is never replaced. Pass `--keep-both` to use the next free numbered name; the command prints the saved path. Use an output filesystem that supports hard links. From the opening and each wipe, scrub forward a few frames to see the motion. Confirm the text remains readable at phone size.

## Change the design

- Edit the headlines and kickers in the `SCENES` list. Each pair of headline lines should be short enough to fit at the intended scale. The renderer shrinks long copy to fit the safe width.
- Each scene uses one base color, one text color, and one accent. Shapes carry across the frame; keep the main text between the side guides.
- The timing and concept are documented in [storyboard.md](storyboard.md). Change pacing before adding more effects.

The optional Seedance/Kling recipe in the parent playbook is separate. Use generated footage as a texture or cutaway if helpful, and keep important titles in this locally rendered typography layer.
