// Records one loop of a ROM as an animated GIF, at 2x and with the
// 8 pixel overscan border cropped like a TV would.
// Usage: node gif.mjs rom.nes out.gif loop [warmup]
// loop is the animation's length in frames. GIF delays count 1/100 s
// and players slow down shorter ones, so it plays at 50 fps.
import fs from 'fs';
import { W, frames } from './capture.js';

const [rom, out, loop, warmup = 60] = process.argv.slice(2);
const CROP = 8, SCALE = 2;
const w = (W - 2 * CROP) * SCALE, h = (240 - 2 * CROP) * SCALE;

// Scaled, cropped pixels as indices into a shared color list.
function indexed(f, colors) {
  const px = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const p = f[(CROP + (y >> 1)) * W + CROP + (x >> 1)];
    if (!colors.has(p)) colors.set(p, colors.size);
    px[y * w + x] = colors.get(p);
  }
  return px;
}

// GIF's variable width LZW, packed into 255 byte sub-blocks.
function lzw(px, bits) {
  const clear = 1 << bits, out = [];
  let size, dict, next, acc = 0, n = 0;
  const emit = code => {
    acc |= code << n; n += size;
    for (; n >= 8; n -= 8, acc >>= 8) out.push(acc & 255);
  };
  const reset = () => { size = bits + 1; dict = new Map(); next = clear + 2; };
  reset(); emit(clear);
  let prefix = px[0];
  for (let i = 1; i < px.length; i++) {
    const key = prefix << 8 | px[i];
    if (dict.has(key)) { prefix = dict.get(key); continue; }
    emit(prefix);
    if (next === 4096) { emit(clear); reset(); }
    else { dict.set(key, next++); if (next > 1 << size) size++; }
    prefix = px[i];
  }
  emit(prefix); emit(clear + 1);
  if (n) out.push(acc & 255);
  const blocks = [bits];
  for (let i = 0; i < out.length; i += 255) {
    const b = out.slice(i, i + 255);
    blocks.push(b.length, ...b);
  }
  return [...blocks, 0];
}

const colors = new Map();
const images = [];
let i = 0;
for (const f of frames(rom, +warmup + +loop)) {
  if (++i > warmup) images.push(indexed(f, colors));
}
const bits = Math.max(2, Math.ceil(Math.log2(colors.size)));
const table = new Array(3 << bits).fill(0);
for (const [p, k] of colors) table.splice(3 * k, 3, p & 255, p >> 8 & 255, p >> 16);

const u16 = v => [v & 255, v >> 8];
const bytes = [
  ...Buffer.from('GIF89a'), ...u16(w), ...u16(h), 0xf0 | bits - 1, 0, 0,
  ...table,
  0x21, 0xff, 11, ...Buffer.from('NETSCAPE2.0'), 3, 1, 0, 0, 0,
];
const chunks = [Buffer.from(bytes)];
for (const px of images) {
  chunks.push(Buffer.from([
    0x21, 0xf9, 4, 0, ...u16(2), 0, 0,
    0x2c, 0, 0, 0, 0, ...u16(w), ...u16(h), 0,
    ...lzw(px, bits),
  ]));
}
chunks.push(Buffer.from([0x3b]));
fs.writeFileSync(out, Buffer.concat(chunks));
console.log(`${images.length} frames, ${colors.size} colors -> ${out}`);
