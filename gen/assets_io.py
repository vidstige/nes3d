"""Writes an encoded animation and the background as the files
nes3d.asm includes."""
from __future__ import annotations
import os
from chr_io import background_base, write_chr
from dedup import Encoding
from lookup_io import write_inc, write_lookup
from nametable import Nametable
from nametable_io import write_nametable
from themes import THEMES, write_palettes


def write(path: str, data: bytes):
    with open(path, 'wb') as f:
        f.write(data)


def write_assets(out_dir: str, encoding: Encoding, nt: Nametable,
                 delay: int):
    tiles, placements = encoding
    os.makedirs(out_dir, exist_ok=True)
    first, second = write_chr(tiles, nt.tiles)
    base = background_base(len(nt.tiles))
    write(os.path.join(out_dir, 'chr0.chr'), first)
    write(os.path.join(out_dir, 'chr1.chr'), second)
    write(os.path.join(out_dir, 'lookup.bin'), write_lookup(placements))
    write(os.path.join(out_dir, 'nametable.bin'), write_nametable(nt, base))
    write(os.path.join(out_dir, 'palettes.bin'), write_palettes(THEMES))
    inc = write_inc(len(placements), delay, len(THEMES))
    write(os.path.join(out_dir, 'anim.inc'), inc.encode())
