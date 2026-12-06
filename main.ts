// Copies the pre-rendered front page (entry.png) into the output
// directory. Node 22, standard library only, no network access.
//
// Rules it enforces before writing anything:
//  - the source must start with the PNG magic bytes
//  - the source must be at most 1 MiB and at most 1024 px on a side
// The output directory is created when it is missing and is never
// deleted: in the grader it is a mount point. The destination path
// comes from MAKEFUN_OUTPUT_DIR, falling back to /output.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function pngSide(buf: Buffer, offset: number): number {
  return buf.readUInt32BE(offset);
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

let bytes: Buffer;
try {
  bytes = readFileSync(source);
} catch {
  fail(`cannot read ${source}`);
}

if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("entry.png does not start with the PNG signature");
}
if (bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes, over the ${MAX_BYTES} byte cap`);
}
// PNG header: width at byte 16, height at byte 20 (big-endian u32).
const width = pngSide(bytes, 16);
const height = pngSide(bytes, 20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  fail(`entry.png is ${width}x${height}, over the ${MAX_SIDE}px cap`);
}

const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
writeFileSync(dest, bytes);
console.log(`wrote ${dest} (${bytes.length} bytes, ${width}x${height})`);
