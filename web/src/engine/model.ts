/**
 * Boop transformer forward pass in plain TypeScript, with a key/value cache.
 *
 * Mirrors src/boop/model.py exactly: token + learned position embeddings,
 * pre-LayerNorm blocks (eps 1e-5) with causal multi-head self-attention and a
 * GELU (exact, erf-based) MLP, a final LayerNorm, and an output layer tied to
 * the token embedding. Each call to step() processes one character, so the
 * cost per generated token is roughly one multiply-add per parameter.
 * Version 2 instead uses rotary queries/keys and a gated causal copy head.
 */

import type { BoopConfig, BrowserManifest } from './types';

interface Layer {
  ln1w: Float32Array; ln1b: Float32Array;
  qkvW: Float32Array; qkvB: Float32Array;
  projW: Float32Array; projB: Float32Array;
  ln2w: Float32Array; ln2b: Float32Array;
  fcW: Float32Array; fcB: Float32Array;
  fc2W: Float32Array; fc2B: Float32Array;
  k: Float32Array; v: Float32Array; // caches: block_size x n_embd
}

const LN_EPS = 1e-5;

/** erf with ~1.2e-7 relative accuracy (Numerical Recipes erfc, Chebyshev fit). */
export function erf(x: number): number {
  const z = Math.abs(x);
  const t = 1 / (1 + 0.5 * z);
  const r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 +
    t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 +
    t * (-0.82215223 + t * 0.17087277)))))))));
  return x >= 0 ? 1 - r : r - 1;
}

function gelu(x: number): number {
  return 0.5 * x * (1 + erf(x / Math.SQRT2));
}

function layerNorm(x: Float32Array, w: Float32Array, b: Float32Array, out: Float32Array): void {
  const n = x.length;
  let mean = 0;
  for (let i = 0; i < n; i++) mean += x[i];
  mean /= n;
  let v = 0;
  for (let i = 0; i < n; i++) {
    const d = x[i] - mean;
    v += d * d;
  }
  const inv = 1 / Math.sqrt(v / n + LN_EPS);
  for (let i = 0; i < n; i++) out[i] = (x[i] - mean) * inv * w[i] + b[i];
}

/** out = W x + b, with W stored row-major as [out][in] (PyTorch Linear layout). */
function matVec(w: Float32Array, b: Float32Array | null, x: Float32Array, out: Float32Array, nIn: number, nOut: number): void {
  for (let o = 0; o < nOut; o++) {
    let s = b ? b[o] : 0;
    const base = o * nIn;
    for (let i = 0; i < nIn; i++) s += w[base + i] * x[i];
    out[o] = s;
  }
}

/**
 * out[t] = W x[t] + b for each of n rows, with the same summation order as matVec, so each row's
 * result is identical to matVec's. The weight row stays in the CPU cache across all n rows.
 */
function matMat(w: Float32Array, b: Float32Array | null, x: Float32Array, out: Float32Array, nIn: number, nOut: number, n: number): void {
  for (let o = 0; o < nOut; o++) {
    const base = o * nIn;
    const bias = b ? b[o] : 0;
    for (let t = 0; t < n; t++) {
      let s = bias;
      const xb = t * nIn;
      for (let i = 0; i < nIn; i++) s += w[base + i] * x[xb + i];
      out[t * nOut + o] = s;
    }
  }
}

/** Tokens processed together by prefill(); small enough to keep the worker responsive to Stop. */
export const PREFILL_CHUNK = 32;

export class BoopModel {
  readonly config: BoopConfig;
  readonly parameterCount: number;
  private readonly tokEmb: Float32Array;
  private readonly posEmb?: Float32Array;
  private readonly rotary?: { cos: Float32Array; sin: Float32Array };
  private readonly pointer?: {
    weight: Float32Array; bias: Float32Array; projection: Float32Array;
    keys: Float32Array; ids: Uint32Array;
  };
  private readonly lnfW: Float32Array;
  private readonly lnfB: Float32Array;
  private readonly layers: Layer[];
  /** Number of positions currently held in the cache. */
  private len = 0;
  // scratch buffers
  private readonly x: Float32Array;
  private readonly h: Float32Array;
  private readonly qkv: Float32Array;
  private readonly att: Float32Array;
  private readonly tmp: Float32Array;
  private readonly ff: Float32Array;
  private readonly scores: Float32Array;
  private readonly logits: Float32Array;

  constructor(manifest: BrowserManifest, buffer: ArrayBuffer) {
    const cfg = manifest.config;
    this.config = cfg;
    if (buffer.byteLength !== manifest.weights.bytes) {
      throw new Error(`Weights file is ${buffer.byteLength} bytes; expected ${manifest.weights.bytes}`);
    }
    const all = new Float32Array(buffer);
    const t = new Map<string, Float32Array>();
    let count = 0;
    for (const e of manifest.tensors) {
      const expected = e.shape.reduce((a, b) => a * b, 1);
      if (expected !== e.length || e.offset % 4 !== 0) throw new Error(`Bad tensor entry ${e.name}`);
      t.set(e.name, all.subarray(e.offset / 4, e.offset / 4 + e.length));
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
    this.tokEmb = get('tok_emb.weight');
    if (cfg.architecture === 'rotary-pointer') {
      const width = C / cfg.n_head;
      const cos = new Float32Array(T * width / 2);
      const sin = new Float32Array(cos.length);
      for (let t = 0; t < T; t++) {
        for (let i = 0; i < width / 2; i++) {
          const angle = Math.fround(t * Math.fround(10000 ** (-2 * i / width)));
          cos[t * width / 2 + i] = Math.cos(angle);
          sin[t * width / 2 + i] = Math.sin(angle);
        }
      }
      this.rotary = { cos, sin };
      this.pointer = {
        weight: get('pointer.weight'), bias: get('pointer.bias'),
        projection: new Float32Array(129), keys: new Float32Array(64 * T), ids: new Uint32Array(T),
      };
    } else {
      this.posEmb = get('pos_emb.weight');
    }
    this.lnfW = get('ln_f.weight');
    this.lnfB = get('ln_f.bias');
    this.layers = [];
    for (let l = 0; l < cfg.n_layer; l++) {
      const p = `blocks.${l}.`;
      this.layers.push({
        ln1w: get(p + 'ln1.weight'), ln1b: get(p + 'ln1.bias'),
        qkvW: get(p + 'attn.qkv.weight'), qkvB: get(p + 'attn.qkv.bias'),
        projW: get(p + 'attn.proj.weight'), projB: get(p + 'attn.proj.bias'),
        ln2w: get(p + 'ln2.weight'), ln2b: get(p + 'ln2.bias'),
        fcW: get(p + 'mlp.fc.weight'), fcB: get(p + 'mlp.fc.bias'),
        fc2W: get(p + 'mlp.proj.weight'), fc2B: get(p + 'mlp.proj.bias'),
        k: new Float32Array(T * C), v: new Float32Array(T * C),
      });
    }
    this.x = new Float32Array(C);
    this.h = new Float32Array(C);
    this.qkv = new Float32Array(3 * C);
    this.att = new Float32Array(C);
    this.tmp = new Float32Array(C);
    this.ff = new Float32Array(4 * C);
    this.scores = new Float32Array(T);
    this.logits = new Float32Array(cfg.vocab_size);
  }

  get length(): number {
    return this.len;
  }

  reset(): void {
    this.len = 0;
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

  /**
   * Feed several tokens at the next positions and return the logits after the last one.
   *
   * Gives bit-for-bit the same cache and logits as calling step() once per token: every output is
   * the same sum of the same products in the same order. The difference is speed. step() reads all
   * the weights once per token; extend() multiplies each weight row by every token of the chunk
   * while the row is in the CPU cache, and computes output logits only for the last token.
   */
  extend(ids: number[]): Float32Array {
    const n = ids.length;
    if (n === 0) throw new Error('extend needs at least one id');
    if (n === 1) return this.step(ids[0]);
    const cfg = this.config;
    const C = cfg.n_embd;
    const H = cfg.n_head;
    const hs = C / H;
    const start = this.len;
    if (start + n > cfg.block_size) throw new Error('context window is full; call prefill with a shorter window');
    const X = new Float32Array(n * C);
    const Hn = new Float32Array(n * C);
    const QKV = new Float32Array(n * 3 * C);
    const ATT = new Float32Array(n * C);
    const TMP = new Float32Array(n * C);
    const FF = new Float32Array(n * 4 * C);
    const { scores } = this;
    for (let t = 0; t < n; t++) {
      const te = ids[t] * C;
      const pe = (start + t) * C;
      for (let i = 0; i < C; i++) X[t * C + i] = this.tokEmb[te + i] + (this.posEmb ? this.posEmb[pe + i] : 0);
    }
    const scale = 1 / Math.sqrt(hs);
    const row = (a: Float32Array, t: number, w: number) => a.subarray(t * w, (t + 1) * w);

    for (const L of this.layers) {
      for (let t = 0; t < n; t++) layerNorm(row(X, t, C), L.ln1w, L.ln1b, row(Hn, t, C));
      matMat(L.qkvW, L.qkvB, Hn, QKV, C, 3 * C, n);
      for (let t = 0; t < n; t++) {
        const pos = start + t;
        const qkv = row(QKV, t, 3 * C);
        if (this.rotary) {
          const { cos, sin } = this.rotary;
          const half = hs / 2;
          for (let off = 0; off < 2 * C; off += hs) {
            for (let i = 0; i < half; i++) {
              const a = qkv[off + i], b = qkv[off + half + i];
              const c = cos[pos * half + i], s = sin[pos * half + i];
              qkv[off + i] = a * c - b * s;
              qkv[off + half + i] = b * c + a * s;
            }
          }
        }
        L.k.set(qkv.subarray(C, 2 * C), pos * C);
        L.v.set(qkv.subarray(2 * C, 3 * C), pos * C);
      }
      for (let t = 0; t < n; t++) {
        const pos = start + t;
        const qkv = row(QKV, t, 3 * C);
        const att = row(ATT, t, C);
        for (let hd = 0; hd < H; hd++) {
          const off = hd * hs;
          let max = -Infinity;
          for (let u = 0; u <= pos; u++) {
            let s = 0;
            const kb = u * C + off;
            for (let i = 0; i < hs; i++) s += qkv[off + i] * L.k[kb + i];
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
          for (let i = 0; i < hs; i++) {
            let acc = 0;
            for (let u = 0; u <= pos; u++) acc += scores[u] * L.v[u * C + off + i];
            att[off + i] = acc / sum;
          }
        }
      }
      matMat(L.projW, L.projB, ATT, TMP, C, C, n);
      for (let i = 0; i < n * C; i++) X[i] += TMP[i];
      for (let t = 0; t < n; t++) layerNorm(row(X, t, C), L.ln2w, L.ln2b, row(Hn, t, C));
      matMat(L.fcW, L.fcB, Hn, FF, C, 4 * C, n);
      for (let i = 0; i < n * 4 * C; i++) FF[i] = gelu(FF[i]);
      matMat(L.fc2W, L.fc2B, FF, TMP, 4 * C, C, n);
      for (let i = 0; i < n * C; i++) X[i] += TMP[i];
    }
    for (let t = 0; t < n; t++) layerNorm(row(X, t, C), this.lnfW, this.lnfB, row(Hn, t, C));
    const h = row(Hn, n - 1, C);
    matVec(this.tokEmb, null, h, this.logits, C, cfg.vocab_size);
    if (this.pointer) {
      const { weight, bias, projection, keys, ids: pids } = this.pointer;
      // Every position needs its pointer key; only the last needs its pointer scores.
      for (let t = 0; t < n; t++) {
        matVec(weight, bias, row(Hn, t, C), projection, C, 129);
        pids[start + t] = ids[t];
        keys.set(projection.subarray(64, 128), (start + t) * 64);
      }
      const pos = start + n - 1;
      let max = -Infinity;
      for (let u = 0; u <= pos; u++) {
        let sum = 0;
        for (let i = 0; i < 64; i++) sum += projection[i] * keys[u * 64 + i];
        scores[u] = sum / 8;
        max = Math.max(max, scores[u]);
      }
      let denom = 0;
      for (let u = 0; u <= pos; u++) {
        scores[u] = Math.exp(scores[u] - max);
        denom += scores[u];
      }
      const strength = 16 / (1 + Math.exp(-projection[128]));
      for (let u = 0; u <= pos; u++) this.logits[pids[u]] += strength * scores[u] / denom;
    }
    this.len = start + n;
    return this.logits;
  }

  /** Feed one token at the next position; returns the logits for the following token. */
  step(id: number): Float32Array {
    const cfg = this.config;
    const C = cfg.n_embd;
    const H = cfg.n_head;
    const hs = C / H;
    const pos = this.len;
    if (pos >= cfg.block_size) throw new Error('context window is full; call prefill with a shorter window');
    const { x, h, qkv, att, tmp, ff, scores } = this;
    const te = id * C;
    const pe = pos * C;
    for (let i = 0; i < C; i++) x[i] = this.tokEmb[te + i] + (this.posEmb ? this.posEmb[pe + i] : 0);
    const scale = 1 / Math.sqrt(hs);

    for (const L of this.layers) {
      // attention
      layerNorm(x, L.ln1w, L.ln1b, h);
      matVec(L.qkvW, L.qkvB, h, qkv, C, 3 * C);
      if (this.rotary) {
        const { cos, sin } = this.rotary;
        const half = hs / 2;
        // Split each query and key head into its real and imaginary halves.
        for (let off = 0; off < 2 * C; off += hs) {
          for (let i = 0; i < half; i++) {
            const a = qkv[off + i], b = qkv[off + half + i];
            const c = cos[pos * half + i], s = sin[pos * half + i];
            qkv[off + i] = a * c - b * s;
            qkv[off + half + i] = b * c + a * s;
          }
        }
      }
      L.k.set(qkv.subarray(C, 2 * C), pe);
      L.v.set(qkv.subarray(2 * C, 3 * C), pe);
      for (let hd = 0; hd < H; hd++) {
        const off = hd * hs;
        let max = -Infinity;
        for (let t = 0; t <= pos; t++) {
          let s = 0;
          const kb = t * C + off;
          for (let i = 0; i < hs; i++) s += qkv[off + i] * L.k[kb + i];
          s *= scale;
          scores[t] = s;
          if (s > max) max = s;
        }
        let sum = 0;
        for (let t = 0; t <= pos; t++) {
          const e = Math.exp(scores[t] - max);
          scores[t] = e;
          sum += e;
        }
        for (let i = 0; i < hs; i++) {
          let acc = 0;
          for (let t = 0; t <= pos; t++) acc += scores[t] * L.v[t * C + off + i];
          att[off + i] = acc / sum;
        }
      }
      matVec(L.projW, L.projB, att, tmp, C, C);
      for (let i = 0; i < C; i++) x[i] += tmp[i];
      // feed-forward
      layerNorm(x, L.ln2w, L.ln2b, h);
      matVec(L.fcW, L.fcB, h, ff, C, 4 * C);
      for (let i = 0; i < 4 * C; i++) ff[i] = gelu(ff[i]);
      matVec(L.fc2W, L.fc2B, ff, tmp, 4 * C, C);
      for (let i = 0; i < C; i++) x[i] += tmp[i];
    }
    layerNorm(x, this.lnfW, this.lnfB, h);
    matVec(this.tokEmb, null, h, this.logits, C, cfg.vocab_size);
    if (this.pointer) {
      const { weight, bias, projection, keys, ids } = this.pointer;
      matVec(weight, bias, h, projection, C, 129);
      ids[pos] = id;
      keys.set(projection.subarray(64, 128), pos * 64);
      let max = -Infinity;
      for (let t = 0; t <= pos; t++) {
        let sum = 0;
        for (let i = 0; i < 64; i++) sum += projection[i] * keys[t * 64 + i];
        scores[t] = sum / 8;
        max = Math.max(max, scores[t]);
      }
      let denom = 0;
      for (let t = 0; t <= pos; t++) {
        scores[t] = Math.exp(scores[t] - max);
        denom += scores[t];
      }
      const strength = 16 / (1 + Math.exp(-projection[128]));
      for (let t = 0; t <= pos; t++) this.logits[ids[t]] += strength * scores[t] / denom;
    }
    this.len = pos + 1;
    return this.logits;
  }
}
