# nes3d

Displays 3D model on a Nintendo Entertainment System (NES)

![icosahedron](milestones/icosahedron.gif)
![torus](milestones/torus.gif)

## Building
Needs Python 3 and [nesasm](https://github.com/camsaul/nesasm). The
Makefile creates a venv in `gen/venv`, renders and encodes the frames
and assembles one NROM image per animation into `build/`.

    make NESASM=path/to/nesasm
    make test

## Running
The `web/` folder runs a ROM in the browser with
[jsnes](https://github.com/bfirsh/jsnes), with colors from a
synthesized NTSC palette (`web/palette.js`) so they match real hardware.
Add `?rom=torus` to the URL for the torus.

    (cd web && npm install)
    ./run.sh

To check the output without a browser, save a contact sheet of every
40th frame:

    cd web && node snapshot.mjs ../build/torus.nes frames.png 160 40

or record one loop, 96 frames for the torus, as a GIF:

    cd web && node gif.mjs ../build/torus.nes torus.gif 96

## How it works
The picture is a 4x8 grid of 8x16 sprites, 64x64 pixels with three
shades plus transparent. The ROM holds at most 256 sprite tiles, and
for every frame a table of which tile each sprite shows and whether it
is flipped. The main loop copies the next table into sprite memory
right after each vblank.

Each animation has a static background, in grays so the cyan object
stands out. Background tiles come out of the same 8KB as the sprite
tiles, at the end of the second pattern table.

- `studio.py`, behind the icosahedron, is a studio sweep: a dark wall
  that brightens toward the object and a softly lit floor, dithered
  between grays. Light varies with height only, so each tile row is
  one tile repeated and the screen costs 21 tiles.
- `ripple.py`, behind the torus, is a checkerboard seen through a sine
  warp, so columns sway with height and rows with width. Each 16x16
  attribute block may swap the two grays through its palette, so a
  block and its inverse share tiles: 41 tiles instead of 70.

`gen/` renders the frames with a small flat shaded rasterizer, with
the light at the camera. The camera orbits the model's y axis, and
the model is oriented so that symmetry does most of the work: with
x = 0 as a mirror plane, the second half of each period is the first
half flipped left-right. Those frames are built by mirroring rather
than rendering, so they match exactly and cost no extra tiles.

- `lossless.py` spins the icosahedron around a 5-fold axis. The view
  repeats every 72 degrees. With only three shades a turning face
  would jump from one to the next, so near each threshold a 2x2
  ordered dither fades it across in 25% steps. Dithering happens
  before mirroring, so mirrored frames stay exact flips. It picks the
  most frames per period that fit beside the background: 44, so 1.6
  degree steps at 60 fps, in 230 tiles.
- `lossy.py` spins a tilted torus in 96 frames at 60 fps, which
  needs 559 distinct tiles. Lloyd iterations pick the 235 tiles and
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
