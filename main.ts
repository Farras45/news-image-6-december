// News-image entry: carries the rendered entry.png beside this file
// into the output directory. Node 22, standard library only, no
// network access.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// The grader sets MAKEFUN_OUTPUT_DIR itself; without it we fall back
// to /output. The output directory is never removed here: it is only
// created when it does not already exist, and entry.png is written
// inside it.

import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const PNG_HEAD = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const BYTE_CAP = 1048576; // 1 MiB gate cap
const SIDE_CAP = 1024; // 1024 px gate cap

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

// Check the picture before copying it: genuine PNG magic bytes,
// inside the byte cap, and no side longer than 1024 px (read from
// the IHDR chunk).
const bytes = readFileSync(source);
if (bytes.length > BYTE_CAP) {
  console.error(`entry.png is ${bytes.length} bytes, over the ${BYTE_CAP}-byte cap`);
  process.exit(1);
}
if (bytes.length < 24 || !PNG_HEAD.every((v, i) => bytes[i] === v)) {
  console.error('entry.png does not start with PNG magic bytes');
  process.exit(1);
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > SIDE_CAP || height > SIDE_CAP) {
  console.error(`entry.png is ${width}x${height} px, over the ${SIDE_CAP}x${SIDE_CAP} cap`);
  process.exit(1);
}

if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
console.log(`copied entry.png (${bytes.length} bytes, ${width}x${height}) to ${target}`);
