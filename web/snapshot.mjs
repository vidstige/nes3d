// Runs a ROM headless and saves every nth frame as a PNG contact sheet.
// Usage: node snapshot.mjs rom.nes out.png [frames] [every]
import fs from 'fs';
import zlib from 'zlib';
import * as jsnes from 'jsnes';

const [rom, out, total = 600, every = 20] = process.argv.slice(2);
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
nes.loadROM(fs.readFileSync(rom).toString('binary'));
for (let i = 1; i <= total; i++) {
  nes.frame();
  if (i % every === 0) frames.push(last);
}

// Crop to the center 128x128 where the sprites are, 8 per row.
const C = 128, x0 = 64, y0 = 64, cols = 8;
const rows = Math.ceil(frames.length / cols);
const sheet = Buffer.alloc(C * cols * C * rows * 3);
frames.forEach((f, n) => {
  for (let y = 0; y < C; y++) for (let x = 0; x < C; x++) {
    const p = f[(y + y0) * W + x + x0]; // 0xBBGGRR
    const o = ((Math.floor(n / cols) * C + y) * C * cols + (n % cols) * C + x) * 3;
    sheet[o] = p & 0xff; sheet[o + 1] = (p >> 8) & 0xff; sheet[o + 2] = (p >> 16) & 0xff;
  }
});
fs.writeFileSync(out, png(sheet, C * cols, C * rows));
console.log(`${frames.length} frames -> ${out}`);
