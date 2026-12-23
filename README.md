# nes3d

Displays 3D model on a Nintendo Entertainment System (NES)

## Building
Needs Python 3 and [nesasm](https://github.com/camsaul/nesasm). The
Makefile creates a venv in `gen/venv`, renders and encodes the frames
and assembles one NROM image per animation into `build/`.

    make NESASM=path/to/nesasm
    make test

## Running
The `web/` folder runs a ROM in the browser with
[jsnes](https://github.com/bfirsh/jsnes). Add `?rom=torus` to the URL
for the torus. A or Select (X or right Ctrl in jsnes) switches between the
neon and pastel themes.

    (cd web && npm install)
    ./run.sh

To check the output without a browser, save a contact sheet of every
40th frame, tapping A at frame 50 to switch theme:

    cd web && node snapshot.mjs ../build/torus.nes frames.png 160 40 full 50

## How it works
The picture is a 4x8 grid of 8x16 sprites, 64x64 pixels with three
shades plus transparent. The ROM holds at most 256 sprite tiles, and
for every frame a table of which tile each sprite shows and whether it
is flipped. The main loop copies the next table into sprite memory
right after each vblank.

Behind it sits a static synthwave scene from `background.py`: a
dithered sky, a striped sun and a perspective grid. Background tiles
come out of the same 8KB as the sprite tiles, so the art follows the
tile grid to keep repeating: the sky changes per tile row, grid lines
start at a tile corner with slopes of 0, 1 and 2 pixels per row, and
the sun's bounds fall on attribute blocks. It costs 64 tiles. The two
themes in `themes.py` are just palettes over the same tiles.

`gen/` renders the frames with a small flat shaded rasterizer, with
the light at the camera. The camera orbits the model's y axis, and
the model is oriented so that symmetry does most of the work: with
x = 0 as a mirror plane, the second half of each period is the first
half flipped left-right. Those frames are built by mirroring rather
than rendering, so they match exactly and cost no extra tiles.

- `lossless.py` spins the icosahedron around a 5-fold axis. The view
  repeats every 72 degrees, and it picks the most frames per period
  that fit beside the background: 50, so 1.44 degree steps at 60 fps,
  in 221 tiles.
- `lossy.py` spins a tilted torus in 96 frames at 60 fps, which
  needs 559 distinct tiles. Lloyd iterations pick the 224 tiles and
  flips that minimize the squared luminance error, see `cluster.py`.
  About 3% of pixels end up off.

## Milestones
Video of nes3d running on actual [NES Hardware](milestones/hardware.mp4)

![nes3d 2018-11-24](milestones/rotate.gif)

_Screen capture of rotating icosahedron_

![3d gif](milestones/renderer-2018-11-17.png)

_Output of software 3d renderer_

## Author
Samuel Carlsson
