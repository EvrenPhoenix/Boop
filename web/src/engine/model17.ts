/**
 * Boop-1.7 forward pass in plain TypeScript with a key/value cache.
 *
 * Mirrors src/boop/swiglu.py: token embeddings, pre-RMSNorm blocks with rotary causal
 * self-attention and a SwiGLU feed-forward layer (no biases), a final RMSNorm, an output layer
 * tied to the embedding, and a gated causal copy head that adds probability mass to the logits of
 * tokens already in the context.
 *
 * step() is extend() with one token, so prefilling a prompt in chunks gives exactly the same cache
 * and logits as reading it one token at a time. Weights may be float32 or int8 with one float32
 * scale per output row (dequantised once when the model is built).
 */

import { PREFILL_CHUNK } from './model';
import type { BrowserManifest, TensorEntry } from './types';

interface Layer {
  norm1: Float32Array; qkv: Float32Array; proj: Float32Array;
  norm2: Float32Array; w1: Float32Array; w3: Float32Array; w2: Float32Array;
  k: Float32Array; v: Float32Array;
}

function rmsNorm(x: Float32Array, w: Float32Array, eps: number, out: Float32Array): void {
  const n = x.length;
  let ss = 0;
  for (let i = 0; i < n; i++) ss += x[i] * x[i];
  const inv = 1 / Math.sqrt(ss / n + eps);
  for (let i = 0; i < n; i++) out[i] = x[i] * inv * w[i];
}

/**
 * out[t] = W x[t] for n rows, W row-major [nOut][nIn].
 *
 * Several rows or tokens are computed together so each weight is loaded once for several sums, but
 * every sum still adds the same products in the same order (i = 0, 1, ...), so the result is
 * bit-for-bit the same whatever n is: chunked prefill and single steps agree exactly.
 */
function matMat(w: Float32Array, x: Float32Array, out: Float32Array, nIn: number, nOut: number, n: number): void {
  let t = 0;
  for (; t + 4 <= n; t += 4) {
    const x0 = t * nIn, x1 = x0 + nIn, x2 = x1 + nIn, x3 = x2 + nIn;
    for (let o = 0; o < nOut; o++) {
      const base = o * nIn;
      let s0 = 0, s1 = 0, s2 = 0, s3 = 0;
      for (let i = 0; i < nIn; i++) {
        const wi = w[base + i];
        s0 += wi * x[x0 + i];
        s1 += wi * x[x1 + i];
        s2 += wi * x[x2 + i];
        s3 += wi * x[x3 + i];
      }
      out[t * nOut + o] = s0;
      out[(t + 1) * nOut + o] = s1;
      out[(t + 2) * nOut + o] = s2;
      out[(t + 3) * nOut + o] = s3;
    }
  }
  for (; t < n; t++) {
    const xb = t * nIn, ob = t * nOut;
    let o = 0;
    for (; o + 4 <= nOut; o += 4) {
      const b0 = o * nIn, b1 = b0 + nIn, b2 = b1 + nIn, b3 = b2 + nIn;
      let s0 = 0, s1 = 0, s2 = 0, s3 = 0;
      for (let i = 0; i < nIn; i++) {
        const xi = x[xb + i];
        s0 += w[b0 + i] * xi;
        s1 += w[b1 + i] * xi;
        s2 += w[b2 + i] * xi;
        s3 += w[b3 + i] * xi;
      }
      out[ob + o] = s0;
      out[ob + o + 1] = s1;
      out[ob + o + 2] = s2;
      out[ob + o + 3] = s3;
    }
    for (; o < nOut; o++) {
      const base = o * nIn;
      let s = 0;
      for (let i = 0; i < nIn; i++) s += w[base + i] * x[xb + i];
      out[ob + o] = s;
    }
  }
}

function readTensor(e: TensorEntry, buffer: ArrayBuffer, copy: boolean): Float32Array {
  if (!e.dtype || e.dtype === 'float32') {
    if (e.offset % 4 !== 0) throw new Error(`Bad tensor entry ${e.name}`);
    const view = new Float32Array(buffer, e.offset, e.length);
    // In an int8 file every matrix is copied out anyway: copying the small float32 tensors too
    // lets the downloaded buffer be freed.
    return copy ? view.slice() : view;
  }
  if (e.dtype === 'int8' && e.scaleOffset !== undefined) {
    const rows = e.shape[0];
    const cols = e.length / rows;
    const q = new Int8Array(buffer, e.offset, e.length);
    const scale = new Float32Array(buffer, e.scaleOffset, rows);
    const out = new Float32Array(e.length);
    for (let r = 0; r < rows; r++) {
      const s = scale[r];
      for (let c = 0; c < cols; c++) out[r * cols + c] = Math.fround(q[r * cols + c] * s);
    }
    return out;
  }
  throw new Error(`Unsupported tensor type for ${e.name}`);
}

export class SwiGLUModel {
  readonly config: BrowserManifest['config'];
  readonly parameterCount: number;
  private readonly tokEmb: Float32Array;
  private readonly normF: Float32Array;
  private readonly layers: Layer[] = [];
  private readonly cos: Float32Array;
  private readonly sin: Float32Array;
  private readonly ptrW: Float32Array;
  private readonly ptrB: Float32Array;
  private readonly ptrKeys: Float32Array;
  private readonly ptrIds: Uint32Array;
  private readonly logits: Float32Array;
  private readonly scores: Float32Array;
  private len = 0;

  constructor(manifest: BrowserManifest, buffer: ArrayBuffer) {
    const cfg = manifest.config;
    this.config = cfg;
    if (buffer.byteLength !== manifest.weights.bytes) {
      throw new Error(`Weights file is ${buffer.byteLength} bytes; expected ${manifest.weights.bytes}`);
    }
    const t = new Map<string, Float32Array>();
    let count = 0;
    for (const e of manifest.tensors) {
      if (e.shape.reduce((a, b) => a * b, 1) !== e.length) throw new Error(`Bad tensor entry ${e.name}`);
      t.set(e.name, readTensor(e, buffer, manifest.weights.dtype === 'int8+float32'));
      count += e.length;
    }
    this.parameterCount = count;
    const get = (name: string): Float32Array => {
      const a = t.get(name);
      if (!a) throw new Error(`Missing tensor ${name}`);
      return a;
    };
    const C = cfg.n_embd;
    const T = cfg.block_size;
    const width = C / cfg.n_head;
    const base = cfg.rope_base ?? 10000;
    this.cos = new Float32Array(T * width / 2);
    this.sin = new Float32Array(T * width / 2);
    for (let p = 0; p < T; p++) {
      for (let i = 0; i < width / 2; i++) {
        const angle = Math.fround(p * Math.fround(base ** (-2 * i / width)));
        this.cos[p * width / 2 + i] = Math.cos(angle);
        this.sin[p * width / 2 + i] = Math.sin(angle);
      }
    }
    this.tokEmb = get('tok_emb.weight');
    this.normF = get('norm_f.weight');
    for (let l = 0; l < cfg.n_layer; l++) {
      const p = `blocks.${l}.`;
      this.layers.push({
        norm1: get(p + 'norm1.weight'), qkv: get(p + 'attn.qkv.weight'), proj: get(p + 'attn.proj.weight'),
        norm2: get(p + 'norm2.weight'), w1: get(p + 'ff.w1.weight'), w3: get(p + 'ff.w3.weight'), w2: get(p + 'ff.w2.weight'),
        k: new Float32Array(T * C), v: new Float32Array(T * C),
      });
    }
    this.ptrW = get('pointer.weight');
    this.ptrB = get('pointer.bias');
    const pw = cfg.pointer_width ?? 64;
    this.ptrKeys = new Float32Array(T * pw);
    this.ptrIds = new Uint32Array(T);
    this.logits = new Float32Array(cfg.vocab_size);
    this.scores = new Float32Array(T);
  }

  get length(): number {
    return this.len;
  }

  reset(): void {
    this.len = 0;
  }

  /**
   * Keep the longest cached prefix of `ids` (never all of it, so the last token is always run
   * again and gives fresh logits) and return its length: the caller extends from there. The cache
   * of a position depends only on the tokens up to it, so this gives exactly the state a full
   * prefill would.
   */
  reuse(ids: number[]): number {
    const limit = Math.min(this.len, ids.length - 1);
    let n = 0;
    while (n < limit && this.ptrIds[n] === ids[n]) n++;
    this.len = n;
    return n;
  }

  /** Clear the cache and run `ids` (at most block_size of them); returns logits after the last one. */
  prefill(ids: number[]): Float32Array {
    if (ids.length === 0) throw new Error('prefill needs at least one id');
    if (ids.length > this.config.block_size) throw new Error('prefill longer than the context window');
    this.reset();
    let out = this.logits;
    for (let i = 0; i < ids.length; i += PREFILL_CHUNK) out = this.extend(ids.slice(i, i + PREFILL_CHUNK));
    return out;
  }

  step(id: number): Float32Array {
    return this.extend([id]);
  }

  /** Feed tokens at the next positions and return the logits after the last one. */
  extend(ids: number[]): Float32Array {
    const n = ids.length;
    if (n === 0) throw new Error('extend needs at least one id');
    const cfg = this.config;
    const C = cfg.n_embd, H = cfg.n_head, hs = C / H, F = cfg.ff_hidden!;
    const eps = cfg.norm_eps ?? 1e-5;
    const start = this.len;
    if (start + n > cfg.block_size) throw new Error('context window is full; call prefill with a shorter window');
    const X = new Float32Array(n * C), Hn = new Float32Array(n * C), QKV = new Float32Array(n * 3 * C);
    const ATT = new Float32Array(n * C), TMP = new Float32Array(n * C);
    const A = new Float32Array(n * F), B = new Float32Array(n * F);
    const row = (a: Float32Array, i: number, w: number) => a.subarray(i * w, (i + 1) * w);
    for (let i = 0; i < n; i++) X.set(this.tokEmb.subarray(ids[i] * C, ids[i] * C + C), i * C);
    const scale = 1 / Math.sqrt(hs);
    const half = hs / 2;
    const { scores } = this;
    for (const L of this.layers) {
      for (let i = 0; i < n; i++) rmsNorm(row(X, i, C), L.norm1, eps, row(Hn, i, C));
      matMat(L.qkv, Hn, QKV, C, 3 * C, n);
      for (let i = 0; i < n; i++) {
        const pos = start + i;
        const qkv = row(QKV, i, 3 * C);
        for (let off = 0; off < 2 * C; off += hs) {
          for (let j = 0; j < half; j++) {
            const a = qkv[off + j], b = qkv[off + half + j];
            const c = this.cos[pos * half + j], s = this.sin[pos * half + j];
            qkv[off + j] = a * c - b * s;
            qkv[off + half + j] = b * c + a * s;
          }
        }
        L.k.set(qkv.subarray(C, 2 * C), pos * C);
        L.v.set(qkv.subarray(2 * C, 3 * C), pos * C);
      }
      for (let i = 0; i < n; i++) {
        const pos = start + i;
        const qkv = row(QKV, i, 3 * C);
        const att = row(ATT, i, C);
        for (let h = 0; h < H; h++) {
          const off = h * hs;
          let max = -Infinity;
          for (let u = 0; u <= pos; u++) {
            let s = 0;
            const kb = u * C + off;
            for (let j = 0; j < hs; j++) s += qkv[off + j] * L.k[kb + j];
            s *= scale;
            scores[u] = s;
            if (s > max) max = s;
          }
          let sum = 0;
          for (let u = 0; u <= pos; u++) {
            const e = Math.exp(scores[u] - max);
            scores[u] = e;
            sum += e;
          }
          for (let j = 0; j < hs; j++) {
            let acc = 0;
            for (let u = 0; u <= pos; u++) acc += scores[u] * L.v[u * C + off + j];
            att[off + j] = acc / sum;
          }
        }
      }
      matMat(L.proj, ATT, TMP, C, C, n);
      for (let i = 0; i < n * C; i++) X[i] += TMP[i];
      for (let i = 0; i < n; i++) rmsNorm(row(X, i, C), L.norm2, eps, row(Hn, i, C));
      matMat(L.w1, Hn, A, C, F, n);
      matMat(L.w3, Hn, B, C, F, n);
      for (let i = 0; i < n * F; i++) {
        const a = A[i];
        A[i] = (a / (1 + Math.exp(-a))) * B[i];
      }
      matMat(L.w2, A, TMP, F, C, n);
      for (let i = 0; i < n * C; i++) X[i] += TMP[i];
    }
    for (let i = 0; i < n; i++) rmsNorm(row(X, i, C), this.normF, eps, row(Hn, i, C));
    const h = row(Hn, n - 1, C);
    matMat(this.tokEmb, h, this.logits, C, cfg.vocab_size, 1);
    // Copy head: every position stores its key; only the last position scores the context.
    const pw = cfg.pointer_width ?? 64;
    const strength = cfg.pointer_strength ?? 16;
    const proj = new Float32Array(2 * pw + 1);
    for (let i = 0; i < n; i++) {
      const hi = row(Hn, i, C);
      for (let o = 0; o < 2 * pw + 1; o++) {
        let s = this.ptrB[o];
        for (let j = 0; j < C; j++) s += this.ptrW[o * C + j] * hi[j];
        proj[o] = s;
      }
      this.ptrIds[start + i] = ids[i];
      this.ptrKeys.set(proj.subarray(pw, 2 * pw), (start + i) * pw);
    }
    const pos = start + n - 1;
    const denomScale = Math.sqrt(pw);
    let max = -Infinity;
    for (let u = 0; u <= pos; u++) {
      let s = 0;
      for (let j = 0; j < pw; j++) s += proj[j] * this.ptrKeys[u * pw + j];
      scores[u] = s / denomScale;
      if (scores[u] > max) max = scores[u];
    }
    let denom = 0;
    for (let u = 0; u <= pos; u++) {
      scores[u] = Math.exp(scores[u] - max);
      denom += scores[u];
    }
    const g = strength / (1 + Math.exp(-proj[2 * pw]));
    for (let u = 0; u <= pos; u++) this.logits[this.ptrIds[u]] += g * scores[u] / denom;
    this.len = start + n;
    return this.logits;
  }
}
