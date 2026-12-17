// Builds Boop 2's WebAssembly SIMD kernel and writes src/engine/simd-kernel.ts (base64 + SHA-256).
//
//   node scripts/build-wasm.mjs
//
// The module imports one memory ("env", "mem") and exports
//   qmatvec(w, x, out, sc, r0, r1, cols, group)
// which computes, for rows r0..r1-1 of an int8 matrix (row-major, `cols` wide) with one float32 scale
// per `group` consecutive values of a row:  out[r] = sum_g scale[r, g] * sum_{i in g} w[r, i] * x[i].
// int8-per-row weights use group = cols; int4 weights (widened to int8 at load) use group = 32.
// Pointers are byte offsets into the shared memory. The bytes are written by hand below (no
// external assembler), instruction by instruction, so the module can be reviewed and rebuilt.
import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const uleb = (n) => { const o = []; do { let b = n & 0x7f; n >>>= 7; if (n) b |= 0x80; o.push(b); } while (n); return o; };
const sleb = (n) => { const o = []; for (;;) { const b = n & 0x7f; n >>= 7; if ((n === 0 && !(b & 0x40)) || (n === -1 && b & 0x40)) { o.push(b); return o; } o.push(b | 0x80); } };
const str = (s) => [...uleb(s.length), ...Buffer.from(s)];
const vec = (items) => [...uleb(items.length), ...items.flat()];
const section = (id, body) => [id, ...uleb(body.length), ...body];

// instructions
const I32 = 0x7f, F32 = 0x7d, V128 = 0x7b;
const get = (i) => [0x20, ...uleb(i)], set = (i) => [0x21, ...uleb(i)], tee = (i) => [0x22, ...uleb(i)];
const i32c = (n) => [0x41, ...sleb(n)], f32zero = [0x43, 0, 0, 0, 0];
const i32add = [0x6a], i32mul = [0x6c], i32shl = [0x74], i32ltu = [0x49], i32divu = [0x6e];
const f32add = [0x92], f32mul = [0x94];
const f32load = (off = 0) => [0x2a, 2, ...uleb(off)], f32store = [0x38, 2, 0];
const simd = (op, ...imm) => [0xfd, ...uleb(op), ...imm];
const v128load = (off = 0) => simd(0x00, 0, ...uleb(off)); // align 2^0 (unaligned allowed)
const v128zero = simd(0x0c, ...new Array(16).fill(0));
const ext16lo = simd(0x87), ext16hi = simd(0x88), ext32lo = simd(0xa7), ext32hi = simd(0xa8);
const cvt = simd(0xfa), f4add = simd(0xe4), f4mul = simd(0xe6), lane = (k) => simd(0x1f, k);
const block = (body) => [0x02, 0x40, ...body, 0x0b], loop = (body) => [0x03, 0x40, ...body, 0x0b];
const brIf = (d) => [0x0d, ...uleb(d)], br = (d) => [0x0c, ...uleb(d)];

// params: 0 w, 1 x, 2 out, 3 sc, 4 r0, 5 r1, 6 cols, 7 group; locals below
const R = 8, G = 9, Ix = 10, NG = 11, WROW = 12, SROW = 13, GI = 14, TOT = 15, ACC = 16, V = 17, H = 18;
const mac = (hiOrLo, part, xoff) => [ // acc += f32(ext(part(h))) * x[gi + i + xoff]
  ...get(ACC), ...get(hiOrLo), ...part, ...cvt,
  ...get(1), ...get(GI), ...get(Ix), ...i32add, ...i32c(2), ...i32shl, ...i32add, ...v128load(xoff * 4),
  ...f4mul, ...f4add, ...set(ACC),
];
const body = [
  // ng = cols / group
  ...get(6), ...get(7), ...i32divu, ...set(NG),
  ...get(4), ...set(R),
  ...block(loop([
    ...get(R), ...get(5), ...i32ltu, 0x45 /* i32.eqz */, ...brIf(1),
    // wrow = w + r * cols ; srow = sc + r * ng * 4
    ...get(0), ...get(R), ...get(6), ...i32mul, ...i32add, ...set(WROW),
    ...get(3), ...get(R), ...get(NG), ...i32mul, ...i32c(2), ...i32shl, ...i32add, ...set(SROW),
    ...f32zero, ...set(TOT),
    ...i32c(0), ...set(G),
    ...block(loop([
      ...get(G), ...get(NG), ...i32ltu, 0x45, ...brIf(1),
      ...get(G), ...get(7), ...i32mul, ...set(GI),
      ...v128zero, ...set(ACC),
      ...i32c(0), ...set(Ix),
      ...block(loop([
        ...get(Ix), ...get(7), ...i32ltu, 0x45, ...brIf(1),
        // v = 16 int8 weights at wrow + gi + i
        ...get(WROW), ...get(GI), ...i32add, ...get(Ix), ...i32add, ...v128load(0), ...set(V),
        ...get(V), ...ext16lo, ...set(H),
        ...mac(H, ext32lo, 0), ...mac(H, ext32hi, 4),
        ...get(V), ...ext16hi, ...set(H),
        ...mac(H, ext32lo, 8), ...mac(H, ext32hi, 12),
        ...get(Ix), ...i32c(16), ...i32add, ...set(Ix),
        ...br(0),
      ])),
      // tot += (acc0 + acc1 + acc2 + acc3) * scale[g]
      ...get(TOT),
      ...get(ACC), ...lane(0), ...get(ACC), ...lane(1), ...f32add, ...get(ACC), ...lane(2), ...f32add, ...get(ACC), ...lane(3), ...f32add,
      ...get(SROW), ...get(G), ...i32c(2), ...i32shl, ...i32add, ...f32load(0), ...f32mul, ...f32add, ...set(TOT),
      ...get(G), ...i32c(1), ...i32add, ...set(G),
      ...br(0),
    ])),
    ...get(2), ...get(R), ...i32c(2), ...i32shl, ...i32add, ...get(TOT), ...f32store,
    ...get(R), ...i32c(1), ...i32add, ...set(R),
    ...br(0),
  ])),
];
const locals = vec([[...uleb(7), I32], [...uleb(1), F32], [...uleb(3), V128]]);
const code = [...locals, ...body, 0x0b];
const bytes = new Uint8Array([
  0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00,
  ...section(1, vec([[0x60, ...vec(new Array(8).fill([I32])), 0x00]])), // type: (i32 x8) -> ()
  ...section(2, vec([[...str('env'), ...str('mem'), 0x02, 0x00, 0x01]])), // import memory, min 1 page
  ...section(3, vec([[0x00]])),
  ...section(7, vec([[...str('qmatvec'), 0x00, 0x00]])),
  ...section(10, vec([[...uleb(code.length), ...code]])),
]);
if (!WebAssembly.validate(bytes)) throw new Error('generated module does not validate');
const sha = createHash('sha256').update(bytes).digest('hex');
const out = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'src', 'engine', 'simd-kernel.ts');
writeFileSync(out, `// Generated by scripts/build-wasm.mjs; do not edit. ${bytes.length} bytes.\n` +
  `export const SIMD_KERNEL_SHA256 = '${sha}';\nexport const SIMD_KERNEL_BASE64 = '${Buffer.from(bytes).toString('base64')}';\n`);
console.log(`wrote ${out}: ${bytes.length} bytes, sha256 ${sha}`);
