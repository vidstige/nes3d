"""Writes an encoded animation as the files nes3d.asm includes."""
from __future__ import annotations
import os
from chr_io import write_chr
from dedup import Encoding
from lookup_io import write_inc, write_lookup


def write_assets(out_dir: str, encoding: Encoding, delay: int):
    tiles, placements = encoding
    os.makedirs(out_dir, exist_ok=True)
    low, high = write_chr(tiles)
    with open(os.path.join(out_dir, 'chr0.chr'), 'wb') as f:
        f.write(low)
    with open(os.path.join(out_dir, 'chr1.chr'), 'wb') as f:
        f.write(high)
    with open(os.path.join(out_dir, 'lookup.bin'), 'wb') as f:
        f.write(write_lookup(placements))
    with open(os.path.join(out_dir, 'anim.inc'), 'w') as f:
        f.write(write_inc(len(placements), delay))
