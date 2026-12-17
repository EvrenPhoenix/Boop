/**
 * Boop 2 forward pass (browser format version 4) in TypeScript, with a key/value cache.
 *
 * Mirrors src/boop/model2.py: token embedding, 12 pre-RMSNorm blocks with rotary multi-head
 * attention (12 heads of 64) and a SwiGLU feed-forward layer (2,048), no biases, final RMSNorm and an
 * output layer tied to the embedding. A chat is one segment starting at position 0, so the cache
 * index is the rotary position.
 *
 * Weights stay quantised in memory (the int4 export is widened to one byte per value at load, with
 * float32 group scales) and are dequantised inside the dot products, so a 100M-parameter model needs
 * about 110 MB rather than 400 MB of float32.
 */

export interface Model2Config {
  vocab: number; width: number; layers: number; heads: number; head_dim: number; ffn: number;
  context: number; rope_theta: number; norm_eps: number;
}

export type Enc = 'f32' | 'int8r' | 'int4g';

export interface Tensor2Entry {
  name: string; shape: number[]; encoding: Enc; offset: number; data_bytes: number;
  scale_offset?: number; scale_bytes?: number; group?: number;
}

import { SIMD_KERNEL_BASE64 } from './simd-kernel';

type Kernel = (w: number, x: number, out: number, sc: number, r0: number, r1: number, cols: number, group: number) => void;

/** One WebAssembly memory holding every quantised matrix, plus scratch for one input and one output
 *  vector. Sized once at load (no growth, so typed-array views never detach). */
export class SimdArena {
  readonly mem: WebAssembly.Memory;
  readonly kernel: Kernel;
  private top = 0;
  readonly xOff: number;
  readonly outOff: number;

  private constructor(mem: WebAssembly.Memory, kernel: Kernel, scratch: number) {
    this.mem = mem;
    this.kernel = kernel;
    this.xOff = this.alloc(scratch * 4);
    this.outOff = this.alloc(scratch * 4);
  }

  static supported(): boolean {
    try {
      return typeof WebAssembly === 'object' && WebAssembly.validate(Uint8Array.from(atob(SIMD_KERNEL_BASE64), (c) => c.charCodeAt(0)));
    } catch {
      return false;
    }
  }

  static create(bytes: number, scratch: number): SimdArena {
    const pages = Math.ceil((bytes + scratch * 8 + 4096) / 65536);
    const mem = new WebAssembly.Memory({ initial: pages, maximum: pages });
    const mod = new WebAssembly.Module(Uint8Array.from(atob(SIMD_KERNEL_BASE64), (c) => c.charCodeAt(0)));
    const inst = new WebAssembly.Instance(mod, { env: { mem } });
    return new SimdArena(mem, inst.exports.qmatvec as Kernel, scratch);
  }

  alloc(bytes: number): number {
    const off = this.top;
    this.top += (bytes + 15) & ~15;
    if (this.top > this.mem.buffer.byteLength) throw new Error('model arena too small');
    return off;
  }
}

/** A matrix [rows][cols] with its own dequantising dot product. */
export class QMatrix {
  constructor(
    readonly rows: number, readonly cols: number, readonly enc: Enc,
    readonly f: Float32Array | null, readonly q: Int8Array | null, readonly scale: Float32Array | null, readonly group: number,
    readonly arena: SimdArena | null = null,
  ) {}

  /** out[r] = W[r] . x  for r in [r0, r1). */
  matvec(x: Float32Array, xo: number, out: Float32Array, oo: number, r0 = 0, r1 = this.rows): void {
    const n = this.cols;
    const A = this.arena;
    if (A && this.q && this.scale) {
      const buf = A.mem.buffer;
      new Float32Array(buf, A.xOff, n).set(x.subarray(xo, xo + n));
      A.kernel(this.q.byteOffset, A.xOff, A.outOff, this.scale.byteOffset, r0, r1, n, this.enc === 'int8r' ? n : this.group);
      out.set(new Float32Array(buf, A.outOff + r0 * 4, r1 - r0), oo + r0);
      return;
    }
    if (this.enc === 'f32') {
      const w = this.f!;
      for (let r = r0; r < r1; r++) {
        const b = r * n;
        let s = 0;
        for (let i = 0; i < n; i++) s += w[b + i] * x[xo + i];
        out[oo + r] = s;
      }
    } else if (this.enc === 'int8r') {
      const w = this.q!, sc = this.scale!;
      for (let r = r0; r < r1; r++) {
        const b = r * n;
        let s0 = 0, s1 = 0, s2 = 0, s3 = 0;
        for (let i = 0; i < n; i += 4) {
          s0 += w[b + i] * x[xo + i];
          s1 += w[b + i + 1] * x[xo + i + 1];
          s2 += w[b + i + 2] * x[xo + i + 2];
          s3 += w[b + i + 3] * x[xo + i + 3];
        }
        out[oo + r] = (s0 + s1 + s2 + s3) * sc[r];
      }
    } else {
      const w = this.q!, sc = this.scale!, g = this.group, ng = n / g;
      for (let r = r0; r < r1; r++) {
        const b = r * n;
        let tot = 0;
        for (let k = 0; k < ng; k++) {
          const gb = b + k * g, xb = xo + k * g;
          let s0 = 0, s1 = 0, s2 = 0, s3 = 0;
          for (let i = 0; i < g; i += 4) {
            s0 += w[gb + i] * x[xb + i];
            s1 += w[gb + i + 1] * x[xb + i + 1];
            s2 += w[gb + i + 2] * x[xb + i + 2];
            s3 += w[gb + i + 3] * x[xb + i + 3];
          }
          tot += (s0 + s1 + s2 + s3) * sc[r * ng + k];
        }
        out[oo + r] = tot;
      }
    }
  }

  /** out[t*rows + r] = W[r] . x[t*cols ..] for n tokens; same arithmetic as matvec, row reused from cache. */
  matmat(x: Float32Array, n: number, out: Float32Array): void {
    if (this.arena) {
      for (let t = 0; t < n; t++) this.matvec(x, t * this.cols, out, t * this.rows);
      return;
    }
    for (let r = 0; r < this.rows; r++) {
      for (let t = 0; t < n; t++) this.matvec(x, t * this.cols, out, t * this.rows, r, r + 1);
    }
  }

  /** Row r dequantised into out (embedding lookup). */
  row(r: number, out: Float32Array): void {
    const n = this.cols, b = r * n;
    if (this.enc === 'f32') out.set(this.f!.subarray(b, b + n));
    else if (this.enc === 'int8r') { const s = this.scale![r]; for (let i = 0; i < n; i++) out[i] = this.q![b + i] * s; }
    else { const g = this.group, ng = n / g; for (let i = 0; i < n; i++) out[i] = this.q![b + i] * this.scale![r * ng + ((i / g) | 0)]; }
  }
}

function f16(h: number): number {
  const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 0x1f, m = h & 0x3ff;
  if (e === 0) return s * m * 2 ** -24;
  if (e === 31) return m ? NaN : s * Infinity;
  return s * (1 + m / 1024) * 2 ** (e - 15);
}

/** Build a tensor from the concatenated shard stream. */
/** Bytes a SimdArena needs for these tensors (quantised matrices and their float32 scales). */
export function arenaBytes(tensors: Tensor2Entry[]): number {
  let n = 0;
  for (const e of tensors) {
    if (e.encoding === 'f32') continue;
    const [rows, cols] = e.shape;
    n += ((rows * cols + 15) & ~15) + ((4 * (e.encoding === 'int8r' ? rows : (rows * cols) / e.group!) + 15) & ~15);
  }
  return n;
}

export function readTensor(e: Tensor2Entry, buf: Uint8Array, arena: SimdArena | null = null): QMatrix | Float32Array {
  if (arena && e.encoding !== 'f32') {
    const [rows, cols] = e.shape;
    const q = new Int8Array(arena.mem.buffer, arena.alloc(rows * cols), rows * cols);
    let sc: Float32Array;
    if (e.encoding === 'int8r') {
      q.set(new Int8Array(buf.buffer, buf.byteOffset + e.offset, e.data_bytes));
      sc = new Float32Array(arena.mem.buffer, arena.alloc(rows * 4), rows);
      sc.set(new Float32Array(buf.buffer.slice(buf.byteOffset + e.scale_offset!, buf.byteOffset + e.scale_offset! + e.scale_bytes!)));
    } else {
      const packed = buf.subarray(e.offset, e.offset + e.data_bytes);
      for (let i = 0; i < packed.length; i++) {
        const b = packed[i];
        const lo = b & 0xf, hi = b >> 4;
        q[2 * i] = lo > 7 ? lo - 16 : lo;
        q[2 * i + 1] = hi > 7 ? hi - 16 : hi;
      }
      const h = new Uint16Array(buf.buffer.slice(buf.byteOffset + e.scale_offset!, buf.byteOffset + e.scale_offset! + e.scale_bytes!));
      sc = new Float32Array(arena.mem.buffer, arena.alloc(h.length * 4), h.length);
      for (let i = 0; i < h.length; i++) sc[i] = f16(h[i]);
    }
    return new QMatrix(rows, cols, e.encoding, null, q, sc, e.group ?? 0, arena);
  }
  return readTensorPlain(e, buf);
}

function readTensorPlain(e: Tensor2Entry, buf: Uint8Array): QMatrix | Float32Array {
  const view = (off: number, bytes: number) => buf.buffer.slice(buf.byteOffset + off, buf.byteOffset + off + bytes);
  if (e.encoding === 'f32') {
    const f = new Float32Array(view(e.offset, e.data_bytes));
    return e.shape.length === 1 ? f : new QMatrix(e.shape[0], e.shape[1], 'f32', f, null, null, 0);
  }
  const [rows, cols] = e.shape;
  if (e.encoding === 'int8r') {
    return new QMatrix(rows, cols, 'int8r', null, new Int8Array(view(e.offset, e.data_bytes)), new Float32Array(view(e.scale_offset!, e.scale_bytes!)), 0);
  }
  const packed = buf.subarray(e.offset, e.offset + e.data_bytes);
  const q = new Int8Array(rows * cols);
  for (let i = 0; i < packed.length; i++) {
    const b = packed[i];
    const lo = b & 0xf, hi = b >> 4;
    q[2 * i] = lo > 7 ? lo - 16 : lo;
    q[2 * i + 1] = hi > 7 ? hi - 16 : hi;
  }
  const h = new Uint16Array(view(e.scale_offset!, e.scale_bytes!));
  const sc = new Float32Array(h.length);
  for (let i = 0; i < h.length; i++) sc[i] = f16(h[i]);
  return new QMatrix(rows, cols, 'int4g', null, q, sc, e.group!);
}

interface Layer2 {
  n1: Float32Array; n2: Float32Array;
  wq: QMatrix; wk: QMatrix; wv: QMatrix; wo: QMatrix; w1: QMatrix; w3: QMatrix; w2: QMatrix;
  k: Float32Array; v: Float32Array;
}

export class Boop2Model {
  readonly c: Model2Config;
  private readonly embed: QMatrix;
  private readonly norm: Float32Array;
  private readonly layers: Layer2[] = [];
  private readonly cos: Float32Array;
  private readonly sin: Float32Array;
  /** Tokens whose keys and values are in the cache, in order. */
  readonly cached: number[] = [];
  // scratch
  private readonly x: Float32Array; private readonly h: Float32Array; private readonly q: Float32Array;
  private readonly kk: Float32Array; private readonly vv: Float32Array; private readonly att: Float32Array;
  private readonly y: Float32Array; private readonly a: Float32Array; private readonly b: Float32Array;
  private readonly sc: Float32Array; readonly logits: Float32Array;

  constructor(c: Model2Config, tensors: Map<string, QMatrix | Float32Array>) {
    this.c = c;
    const get = (n: string) => { const t = tensors.get(n); if (!t) throw new Error(`missing tensor ${n}`); return t; };
    this.embed = get('embed.weight') as QMatrix;
    this.norm = get('norm.weight') as Float32Array;
    for (let l = 0; l < c.layers; l++) {
      const p = `blocks.${l}.`;
      this.layers.push({
        n1: get(p + 'attn_norm.weight') as Float32Array, n2: get(p + 'ffn_norm.weight') as Float32Array,
        wq: get(p + 'wq.weight') as QMatrix, wk: get(p + 'wk.weight') as QMatrix, wv: get(p + 'wv.weight') as QMatrix,
        wo: get(p + 'wo.weight') as QMatrix, w1: get(p + 'w1.weight') as QMatrix, w3: get(p + 'w3.weight') as QMatrix,
        w2: get(p + 'w2.weight') as QMatrix,
        k: new Float32Array(c.context * c.width), v: new Float32Array(c.context * c.width),
      });
    }
    const half = c.head_dim / 2;
    this.cos = new Float32Array(c.context * half);
    this.sin = new Float32Array(c.context * half);
    for (let p = 0; p < c.context; p++) {
      for (let i = 0; i < half; i++) {
        // float32 rounding as in PyTorch: inv = 1 / theta^(2i/D) in float32, angle = float32(p) * inv
        const inv = Math.fround(1 / Math.fround(c.rope_theta ** Math.fround((2 * i) / c.head_dim)));
        const ang = Math.fround(p * inv);
        this.cos[p * half + i] = Math.cos(ang);
        this.sin[p * half + i] = Math.sin(ang);
      }
    }
    const W = c.width;
    this.x = new Float32Array(W); this.h = new Float32Array(W); this.q = new Float32Array(W);
    this.kk = new Float32Array(W); this.vv = new Float32Array(W); this.att = new Float32Array(W);
    this.y = new Float32Array(W); this.a = new Float32Array(c.ffn); this.b = new Float32Array(c.ffn);
    this.sc = new Float32Array(c.context); this.logits = new Float32Array(c.vocab);
  }

  reset(): void { this.cached.length = 0; }

  /** Keep the cached prefix shared with ids (safe prefix reuse); returns its length. */
  reuse(ids: number[]): number {
    let n = 0;
    while (n < this.cached.length && n < ids.length && this.cached[n] === ids[n]) n++;
    // keep at least one token to compute logits from: re-run the last shared token
    if (n === ids.length && n > 0) n--;
    this.cached.length = n;
    return n;
  }

  private rms(x: Float32Array, w: Float32Array, out: Float32Array): void {
    let ss = 0;
    for (let i = 0; i < x.length; i++) ss += x[i] * x[i];
    const inv = 1 / Math.sqrt(ss / x.length + this.c.norm_eps);
    for (let i = 0; i < x.length; i++) out[i] = x[i] * inv * w[i];
  }

  private rope(v: Float32Array, pos: number): void {
    const D = this.c.head_dim, half = D / 2;
    for (let h = 0; h < this.c.heads; h++) {
      const b = h * D;
      for (let i = 0; i < half; i++) {
        const c = this.cos[pos * half + i], s = this.sin[pos * half + i];
        const x1 = v[b + i], x2 = v[b + half + i];
        v[b + i] = x1 * c - x2 * s;
        v[b + half + i] = x1 * s + x2 * c;
      }
    }
  }

  /** Append one token; returns logits if wanted. */
  step(id: number, wantLogits = true): Float32Array | null {
    const c = this.c, W = c.width, D = c.head_dim, pos = this.cached.length;
    if (pos >= c.context) throw new Error('context full');
    const x = this.x;
    this.embed.row(id, x);
    const scale = 1 / Math.sqrt(D);
    for (const L of this.layers) {
      this.rms(x, L.n1, this.h);
      L.wq.matvec(this.h, 0, this.q, 0);
      L.wk.matvec(this.h, 0, this.kk, 0);
      L.wv.matvec(this.h, 0, this.vv, 0);
      this.rope(this.q, pos);
      this.rope(this.kk, pos);
      L.k.set(this.kk, pos * W);
      L.v.set(this.vv, pos * W);
      for (let hh = 0; hh < c.heads; hh++) {
        const hb = hh * D;
        let mx = -Infinity;
        for (let t = 0; t <= pos; t++) {
          const kb = t * W + hb;
          let s = 0;
          for (let i = 0; i < D; i++) s += this.q[hb + i] * L.k[kb + i];
          s *= scale;
          this.sc[t] = s;
          if (s > mx) mx = s;
        }
        let den = 0;
        for (let t = 0; t <= pos; t++) { const e = Math.exp(this.sc[t] - mx); this.sc[t] = e; den += e; }
        for (let i = 0; i < D; i++) this.att[hb + i] = 0;
        for (let t = 0; t <= pos; t++) {
          const p = this.sc[t] / den, vb = t * W + hb;
          for (let i = 0; i < D; i++) this.att[hb + i] += p * L.v[vb + i];
        }
      }
      L.wo.matvec(this.att, 0, this.y, 0);
      for (let i = 0; i < W; i++) x[i] += this.y[i];
      this.rms(x, L.n2, this.h);
      L.w1.matvec(this.h, 0, this.a, 0);
      L.w3.matvec(this.h, 0, this.b, 0);
      for (let i = 0; i < c.ffn; i++) { const u = this.a[i]; this.a[i] = (u / (1 + Math.exp(-u))) * this.b[i]; }
      L.w2.matvec(this.a, 0, this.y, 0);
      for (let i = 0; i < W; i++) x[i] += this.y[i];
    }
    this.cached.push(id);
    if (!wantLogits) return null;
    this.rms(x, this.norm, this.h);
    this.embed.matvec(this.h, 0, this.logits, 0);
    return this.logits;
  }

  /** Read several tokens; logits for the last one. Works in chunks so each weight row is read once
   *  per chunk; every number is computed exactly as step() would, so results are identical. */
  extend(ids: number[], chunk = 16): Float32Array {
    if (!ids.length) throw new Error('extend needs at least one token');
    for (let i = 0; i < ids.length; i += chunk) this.block(ids.slice(i, i + chunk));
    return this.finalLogits();
  }

  /** Read tokens without computing logits (used between chunks of a long prompt). */
  prefill(ids: number[]): void {
    if (ids.length) this.block(ids);
  }

  finalLogits(): Float32Array {
    this.rms(this.xs.subarray(this.lastRow * this.c.width, (this.lastRow + 1) * this.c.width), this.norm, this.h);
    this.embed.matvec(this.h, 0, this.logits, 0);
    return this.logits;
  }

  private xs = new Float32Array(0); private hs = new Float32Array(0); private qs = new Float32Array(0);
  private ks = new Float32Array(0); private vs = new Float32Array(0); private as = new Float32Array(0);
  private ys = new Float32Array(0); private f1 = new Float32Array(0); private f3 = new Float32Array(0);
  private lastRow = 0;

  private block(ids: number[]): void {
    const c = this.c, W = c.width, D = c.head_dim, n = ids.length, p0 = this.cached.length;
    if (p0 + n > c.context) throw new Error('context full');
    if (this.xs.length < n * W) {
      this.xs = new Float32Array(n * W); this.hs = new Float32Array(n * W); this.qs = new Float32Array(n * W);
      this.ks = new Float32Array(n * W); this.vs = new Float32Array(n * W); this.as = new Float32Array(n * W);
      this.ys = new Float32Array(n * W); this.f1 = new Float32Array(n * c.ffn); this.f3 = new Float32Array(n * c.ffn);
    }
    const row = (a: Float32Array, t: number, w = W) => a.subarray(t * w, (t + 1) * w);
    for (let t = 0; t < n; t++) this.embed.row(ids[t], row(this.xs, t));
    const scale = 1 / Math.sqrt(D);
    for (const L of this.layers) {
      for (let t = 0; t < n; t++) this.rms(row(this.xs, t), L.n1, row(this.hs, t));
      L.wq.matmat(this.hs, n, this.qs);
      L.wk.matmat(this.hs, n, this.ks);
      L.wv.matmat(this.hs, n, this.vs);
      for (let t = 0; t < n; t++) {
        const pos = p0 + t;
        this.rope(row(this.qs, t), pos);
        this.rope(row(this.ks, t), pos);
        L.k.set(row(this.ks, t), pos * W);
        L.v.set(row(this.vs, t), pos * W);
      }
      for (let t = 0; t < n; t++) {
        const pos = p0 + t, q = row(this.qs, t), att = row(this.as, t);
        for (let hh = 0; hh < c.heads; hh++) {
          const hb = hh * D;
          let mx = -Infinity;
          for (let u = 0; u <= pos; u++) {
            const kb = u * W + hb;
            let s = 0;
            for (let i = 0; i < D; i++) s += q[hb + i] * L.k[kb + i];
            s *= scale;
            this.sc[u] = s;
            if (s > mx) mx = s;
          }
          let den = 0;
          for (let u = 0; u <= pos; u++) { const e = Math.exp(this.sc[u] - mx); this.sc[u] = e; den += e; }
          for (let i = 0; i < D; i++) att[hb + i] = 0;
          for (let u = 0; u <= pos; u++) {
            const pr = this.sc[u] / den, vb = u * W + hb;
            for (let i = 0; i < D; i++) att[hb + i] += pr * L.v[vb + i];
          }
        }
      }
      L.wo.matmat(this.as, n, this.ys);
      for (let i = 0; i < n * W; i++) this.xs[i] += this.ys[i];
      for (let t = 0; t < n; t++) this.rms(row(this.xs, t), L.n2, row(this.hs, t));
      L.w1.matmat(this.hs, n, this.f1);
      L.w3.matmat(this.hs, n, this.f3);
      for (let i = 0; i < n * c.ffn; i++) { const u = this.f1[i]; this.f1[i] = (u / (1 + Math.exp(-u))) * this.f3[i]; }
      L.w2.matmat(this.f1, n, this.ys);
      for (let i = 0; i < n * W; i++) this.xs[i] += this.ys[i];
    }
    for (const id of ids) this.cached.push(id);
    this.lastRow = n - 1;
  }
}
