# Media

`motion-graphics-preview.gif` is a 270×480, 12 fps preview of the motion graphics example, for the root README. To regenerate it after changing the reel, render the MP4 as described in [the example's README](../../templates/video/examples/motion-graphics/README.md), then from the folder that holds `motion-graphics.mp4`:

```sh
ffmpeg -i motion-graphics.mp4 -vf "fps=12,scale=270:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 motion-graphics-preview.gif
```

Keep the file under about 1 MB so the README loads quickly.
