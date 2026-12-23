// Runs a ROM headless with the hardware palette.
import fs from 'fs';
import * as jsnes from 'jsnes';
import { usePalette } from './palette.js';

export const W = 256, H = 240;

// Yields each of the first total frames as 0xBBGGRR pixels; taps lists
// frames at which to tap A.
export function* frames(rom, total, taps = []) {
  let last;
  const nes = new jsnes.NES({ onFrame: b => { last = b.slice(); } });
  nes.loadROM(fs.readFileSync(rom));
  usePalette(nes);
  for (let i = 1; i <= total; i++) {
    if (taps.includes(i)) nes.buttonDown(1, jsnes.Controller.BUTTON_A);
    if (taps.includes(i - 2)) nes.buttonUp(1, jsnes.Controller.BUTTON_A);
    nes.frame();
    yield last;
  }
}
