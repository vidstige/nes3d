// Runs a ROM headless and saves every nth frame as a PNG contact sheet.
// Usage: node snapshot.mjs rom.nes out.png [frames] [every] [crop] [press]
// crop is 'full' or 'center' (the 128x128 around the sprites); press
// lists frames at which to tap A, comma separated.
import fs from 'fs';
import zlib from 'zlib';
import * as jsnes from 'jsnes';
import { usePalette } from './palette.js';

const [rom, out, total = 600, every = 20, crop = 'full', press = '']
  = process.argv.slice(2);
const taps = press.split(',').filter(Boolean).map(Number);
const W = 256, H = 240;

function crc32(buf) {
  let c, crc = ~0;
  for (const b of buf) {
    c = (crc ^ b) & 0xff;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    crc = (crc >>> 8) ^ c;
  }
  return ~crc >>> 0;
}

function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}

function png(rgb, w, h) {
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) rgb.copy(raw, y * (w * 3 + 1) + 1, y * w * 3, (y + 1) * w * 3);
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0)),
  ]);
}

const frames = [];
let last;
const nes = new jsnes.NES({ onFrame: b => { last = b.slice(); } });
nes.loadROM(fs.readFileSync(rom));
usePalette(nes);
for (let i = 1; i <= total; i++) {
  if (taps.includes(i)) nes.buttonDown(1, jsnes.Controller.BUTTON_A);
  if (taps.includes(i - 2)) nes.buttonUp(1, jsnes.Controller.BUTTON_A);
  nes.frame();
  if (i % every === 0) frames.push(last);
}

const [cw, ch, x0, y0, cols] =
  crop === 'center' ? [128, 128, 64, 64, 8] : [W, H, 0, 0, 4];
const rows = Math.ceil(frames.length / cols);
const sheet = Buffer.alloc(cw * cols * ch * rows * 3);
frames.forEach((f, n) => {
  for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
    const p = f[(y + y0) * W + x + x0]; // 0xBBGGRR
    const row = Math.floor(n / cols) * ch + y;
    const o = (row * cw * cols + (n % cols) * cw + x) * 3;
    sheet[o] = p & 0xff;
    sheet[o + 1] = (p >> 8) & 0xff;
    sheet[o + 2] = (p >> 16) & 0xff;
  }
});
fs.writeFileSync(out, png(sheet, cw * cols, ch * rows));
console.log(`${frames.length} frames -> ${out}`);
