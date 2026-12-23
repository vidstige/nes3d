// The NTSC 2C02 palette, synthesized from the PPU's composite signal
// levels (after Bisqwit's palette generator) so previews match real
// hardware. jsnes's own table orders some grays differently.
const LOW = [0.350, 0.518, 0.962, 1.550];
const HIGH = [1.094, 1.506, 1.962, 1.962];
const BLACK = 0.518, WHITE = 1.962;
const BURST = 3.9; // colorburst phase, in twelfths of a cycle

const byte = v => Math.max(0, Math.min(255, Math.round(v * 255)));

// One color as 0xBBGGRR, the layout jsnes uses.
function color(index) {
  const hue = index & 15;
  const level = hue < 14 ? index >> 4 : 1;
  const lo = (hue === 0 ? HIGH : LOW)[level];
  const hi = (hue < 13 ? HIGH : LOW)[level];
  let y = 0, i = 0, q = 0;
  for (let p = 0; p < 12; p++) {
    const v = (((hue + p) % 12 < 6 ? hi : lo) - BLACK) / (WHITE - BLACK);
    const a = Math.PI * (p + BURST) / 6;
    y += v / 12;
    i += v * Math.cos(a) / 12;
    q += v * Math.sin(a) / 12;
  }
  const r = byte(y + 0.946882 * i + 0.623557 * q);
  const g = byte(y - 0.274788 * i - 0.635691 * q);
  const b = byte(y - 1.108545 * i + 1.709007 * q);
  return b << 16 | g << 8 | r;
}

export const PALETTE = Array.from({ length: 64 }, (_, n) => color(n));

// Replaces the emulator's palette; call after loading a ROM.
export function usePalette(nes) {
  const table = nes.ppu.palTable;
  table.curTable.set(PALETTE);
  table.makeTables();
  table.currentEmph = -1;
}
