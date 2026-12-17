/**
 * Boop 2 forward pass on WebGPU (browser format version 4).
 *
 * The same arithmetic as model2.ts, run as compute shaders: weights stay in their exported int8-row
 * or int4-group form on the GPU (no widening, no float copy), activations and the key/value cache are
 * float32, and only the final logits (vocab × 4 bytes) are read back per generated token. A prompt is
 * read in blocks of up to MAX_T tokens per submission.
 *
 * Used only when the adapter is a real GPU and every matrix is quantised; otherwise, or if anything
 * here fails (pipeline creation, a self-check, device loss), the host falls back to the WebAssembly
 * engine. Results match the CPU engine to float32 rounding (summation order differs), which the
 * browser tests check against the PyTorch fixture.
 */

import type { Model2Config, Tensor2Entry } from './model2';

/** The model interface the generation loop needs; the CPU engine (Boop2Model) satisfies it too. */
export interface Engine2 {
  readonly c: Model2Config;
  readonly cached: number[];
  reset(): void;
  reuse(ids: number[]): number;
  prefill(ids: number[]): void | Promise<void>;
  finalLogits(): Float32Array | Promise<Float32Array>;
  step(id: number, wantLogits?: boolean): Float32Array | null | Promise<Float32Array | null>;
  dispose?(): void;
}

const MAX_T = 32; // tokens per submitted block
const TT = 8; // tokens per matrix workgroup

const RUN = 'struct Run { T: u32, p0: u32, last: u32, pad: u32 }\n';

const DEQ8 = (i: string) => `(f32(i32(w[(${i}) >> 2u] << (24u - 8u * ((${i}) & 3u))) >> 24u))`;
const DEQ4 = (i: string) => `(f32(i32(w[(${i}) >> 3u] << (28u - 4u * ((${i}) & 7u))) >> 28u))`;
const SC4 = 'fn sc4(j: u32) -> f32 { return unpack2x16float(s[j >> 1u])[j & 1u]; }\n';

function embedShader(q4: boolean): string {
  return `${RUN}override W: u32; override G: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<storage, read> ids: array<u32>;
@group(0) @binding(2) var<storage, read> w: array<u32>;
@group(0) @binding(3) var<storage, read> s: array<${q4 ? 'u32' : 'f32'}>;
@group(0) @binding(4) var<storage, read_write> x: array<f32>;
${q4 ? SC4 : ''}
@compute @workgroup_size(64)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) li: vec3u) {
  let t = wg.x;
  let r = ids[t];
  for (var c = li.x; c < W; c += 64u) {
    let i = r * W + c;
    x[t * W + c] = ${q4 ? `${DEQ4('i')} * sc4(i / G)` : `${DEQ8('i')} * s[r]`};
  }
}`;
}

function rmsShader(): string {
  return `${RUN}override W: u32; override EPS: f32; override FINAL: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<storage, read> x: array<f32>;
@group(0) @binding(2) var<storage, read> g: array<f32>;
@group(0) @binding(3) var<storage, read_write> h: array<f32>;
var<workgroup> red: array<f32, 64>;
@compute @workgroup_size(64)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) li: vec3u) {
  let t = select(wg.x, run.last, FINAL != 0u);
  let o = select(wg.x, 0u, FINAL != 0u);
  var ss = 0.0;
  for (var c = li.x; c < W; c += 64u) { let v = x[t * W + c]; ss += v * v; }
  red[li.x] = ss;
  workgroupBarrier();
  for (var k = 32u; k > 0u; k >>= 1u) {
    if (li.x < k) { red[li.x] += red[li.x + k]; }
    workgroupBarrier();
  }
  let inv = 1.0 / sqrt(red[0] / f32(W) + EPS);
  for (var c = li.x; c < W; c += 64u) { h[o * W + c] = x[t * W + c] * inv * g[c]; }
}`;
}

/** out[t][r] (=|+=) W[r] . in[t]; one workgroup per row and per TT tokens. */
function matShader(q4: boolean): string {
  const per = q4 ? 8 : 4;
  const body = q4
    ? `let sc = sc4((base + k) * 8u / G);
    var q: array<f32, 8>;
    for (var j = 0u; j < 8u; j++) { q[j] = f32(i32(wd << (28u - 4u * j)) >> 28u); }
    let qa = vec4f(q[0], q[1], q[2], q[3]);
    let qb = vec4f(q[4], q[5], q[6], q[7]);
    for (var j = 0u; j < nt; j++) {
      let xb = (t0 + j) * C + k * 8u;
      let a = dot(qa, vec4f(xin[xb], xin[xb + 1u], xin[xb + 2u], xin[xb + 3u]))
            + dot(qb, vec4f(xin[xb + 4u], xin[xb + 5u], xin[xb + 6u], xin[xb + 7u]));
      acc[j] += a * sc;
    }`
    : `var q: array<f32, 4>;
    for (var j = 0u; j < 4u; j++) { q[j] = f32(i32(wd << (24u - 8u * j)) >> 24u); }
    let qa = vec4f(q[0], q[1], q[2], q[3]);
    for (var j = 0u; j < nt; j++) {
      let xb = (t0 + j) * C + k * 4u;
      acc[j] += dot(qa, vec4f(xin[xb], xin[xb + 1u], xin[xb + 2u], xin[xb + 3u]));
    }`;
  return `${RUN}struct Dims { R: u32, C: u32, add: u32, oneT: u32 }
override G: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<uniform> d: Dims;
@group(0) @binding(2) var<storage, read> w: array<u32>;
@group(0) @binding(3) var<storage, read> s: array<${q4 ? 'u32' : 'f32'}>;
@group(0) @binding(4) var<storage, read> xin: array<f32>;
@group(0) @binding(5) var<storage, read_write> out: array<f32>;
var<workgroup> red: array<f32, ${64 * TT}>;
${q4 ? SC4 : ''}
@compute @workgroup_size(64)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) li: vec3u) {
  let r = wg.x;
  let t0 = wg.y * ${TT}u;
  let T = select(run.T, 1u, d.oneT != 0u);
  let nt = min(${TT}u, T - t0);
  let C = d.C;
  let words = C / ${per}u;
  let base = r * words;
  var acc: array<f32, ${TT}>;
  for (var k = li.x; k < words; k += 64u) {
    let wd = w[base + k];
    ${body}
  }
  for (var j = 0u; j < ${TT}u; j++) { red[j * 64u + li.x] = acc[j]; }
  workgroupBarrier();
  for (var k = 32u; k > 0u; k >>= 1u) {
    if (li.x < k) { for (var j = 0u; j < ${TT}u; j++) { red[j * 64u + li.x] += red[j * 64u + li.x + k]; } }
    workgroupBarrier();
  }
  if (li.x < nt) {
    let v = red[li.x * 64u]${q4 ? '' : ' * s[r]'};
    let o = (t0 + li.x) * d.R + r;
    if (d.add != 0u) { out[o] = out[o] + v; } else { out[o] = v; }
  }
}`;
}

function ropeShader(): string {
  return `${RUN}override W: u32; override HD: u32; override CTX: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<storage, read_write> q: array<f32>;
@group(0) @binding(2) var<storage, read> k: array<f32>;
@group(0) @binding(3) var<storage, read> v: array<f32>;
@group(0) @binding(4) var<storage, read_write> kc: array<f32>;
@group(0) @binding(5) var<storage, read_write> vc: array<f32>;
@group(0) @binding(6) var<storage, read> cs: array<f32>;
@compute @workgroup_size(32)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) li: vec3u) {
  let half = HD / 2u;
  let i = li.x;
  if (i >= half) { return; }
  let t = wg.x;
  let h = wg.y;
  let pos = run.p0 + t;
  let c = cs[pos * half + i];
  let s = cs[CTX * half + pos * half + i];
  let b = t * W + h * HD;
  let q1 = q[b + i];
  let q2 = q[b + half + i];
  q[b + i] = q1 * c - q2 * s;
  q[b + half + i] = q1 * s + q2 * c;
  let k1 = k[b + i];
  let k2 = k[b + half + i];
  let kb = pos * W + h * HD;
  kc[kb + i] = k1 * c - k2 * s;
  kc[kb + half + i] = k1 * s + k2 * c;
  vc[kb + i] = v[b + i];
  vc[kb + half + i] = v[b + half + i];
}`;
}

function attnShader(): string {
  return `${RUN}override W: u32; override HD: u32; override CTX: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<storage, read> q: array<f32>;
@group(0) @binding(2) var<storage, read> kc: array<f32>;
@group(0) @binding(3) var<storage, read> vc: array<f32>;
@group(0) @binding(4) var<storage, read_write> att: array<f32>;
var<workgroup> sc: array<f32, CTX>;
var<workgroup> qs: array<f32, HD>;
var<workgroup> red: array<f32, 64>;
@compute @workgroup_size(64)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) li: vec3u) {
  let t = wg.x;
  let hb = wg.y * HD;
  let n = run.p0 + t + 1u;
  let qb = t * W + hb;
  if (li.x < HD) { qs[li.x] = q[qb + li.x]; }
  workgroupBarrier();
  let scale = 1.0 / sqrt(f32(HD));
  var mx = -3.0e38;
  for (var u = li.x; u < n; u += 64u) {
    let kb = u * W + hb;
    var s = 0.0;
    for (var i = 0u; i < HD; i++) { s += qs[i] * kc[kb + i]; }
    s = s * scale;
    sc[u] = s;
    mx = max(mx, s);
  }
  red[li.x] = mx;
  workgroupBarrier();
  for (var k = 32u; k > 0u; k >>= 1u) {
    if (li.x < k) { red[li.x] = max(red[li.x], red[li.x + k]); }
    workgroupBarrier();
  }
  let m = red[0];
  workgroupBarrier();
  var sum = 0.0;
  for (var u = li.x; u < n; u += 64u) { let e = exp(sc[u] - m); sc[u] = e; sum += e; }
  red[li.x] = sum;
  workgroupBarrier();
  for (var k = 32u; k > 0u; k >>= 1u) {
    if (li.x < k) { red[li.x] += red[li.x + k]; }
    workgroupBarrier();
  }
  let den = red[0];
  if (li.x < HD) {
    var a = 0.0;
    for (var u = 0u; u < n; u++) { a += (sc[u] / den) * vc[u * W + hb + li.x]; }
    att[qb + li.x] = a;
  }
}`;
}

function swigluShader(): string {
  return `${RUN}override FF: u32;
@group(0) @binding(0) var<uniform> run: Run;
@group(0) @binding(1) var<storage, read_write> a: array<f32>;
@group(0) @binding(2) var<storage, read> b: array<f32>;
@compute @workgroup_size(256)
fn main(@builtin(global_invocation_id) gi: vec3u) {
  let i = gi.x;
  if (i >= run.T * FF) { return; }
  let u = a[i];
  a[i] = u / (1.0 + exp(-u)) * b[i];
}`;
}

/** A WebGPU device on a hardware adapter, or null. `allowSoftware` admits CPU-emulated adapters (tests). */
export async function requestGpu(allowSoftware = false): Promise<GPUDevice | null> {
  const gpu = typeof navigator !== 'undefined' ? navigator.gpu : undefined;
  if (!gpu) return null;
  try {
    const ad = await gpu.requestAdapter({ powerPreference: 'high-performance' });
    if (!ad) return null;
    const info = ad.info;
    const software = !!info?.isFallbackAdapter || /swiftshader|llvmpipe|software/i.test(`${info?.architecture} ${info?.description}`);
    if (software && !allowSoftware) return null;
    return await ad.requestDevice();
  } catch {
    return null;
  }
}

interface Mat { R: number; C: number; enc: 'int8r' | 'int4g'; w: GPUBuffer; s: GPUBuffer; dims: GPUBuffer }

// GPUBufferUsage values fixed by the WebGPU specification (the global is absent where WebGPU is).
const U = { MAP_READ: 0x0001, COPY_SRC: 0x0004, COPY_DST: 0x0008, UNIFORM: 0x0040, STORAGE: 0x0080 };

export class GpuBoop2Model implements Engine2 {
  readonly cached: number[] = [];
  /** Set when the device is lost or reports an error; every later call throws. */
  failure: string | null = null;
  onLost: ((why: string) => void) | null = null;
  private readonly owned: GPUBuffer[] = [];
  private readonly bufs: Record<string, GPUBuffer> = {};
  private pipes!: Record<string, GPUComputePipeline>;
  private embed!: Mat;
  private plan: { pipe: string; bg: GPUBindGroup; x: number | 'T' | 'ffT'; y: number | 'ty' }[] = [];
  private finalPlan: { pipe: string; bg: GPUBindGroup; x: number; y: number }[] = [];
  private busy: Promise<unknown> = Promise.resolve();

  private constructor(readonly c: Model2Config, private readonly dev: GPUDevice) {
    void dev.lost.then((i) => {
      if (this.failure) return;
      this.failure = `WebGPU device lost (${i.reason ?? 'unknown'}${i.message ? `: ${i.message}` : ''})`;
      this.onLost?.(this.failure);
    });
    dev.onuncapturederror = (e) => {
      this.failure ??= `WebGPU error: ${e.error.message}`;
    };
  }

  static async create(dev: GPUDevice, c: Model2Config, tensors: Tensor2Entry[], stream: Uint8Array): Promise<GpuBoop2Model> {
    if (c.head_dim > 64 || c.head_dim % 2 || c.width % 8 || c.ffn % 8 || c.context > 4096) throw new Error('shape not supported on WebGPU');
    const m = new GpuBoop2Model(c, dev);
    try {
      dev.pushErrorScope('validation');
      dev.pushErrorScope('out-of-memory');
      await m.build(tensors, stream);
      const oom = await dev.popErrorScope();
      const val = await dev.popErrorScope();
      if (oom || val) throw new Error((oom ?? val)!.message);
      // self-check: one token must give finite logits
      const lg = await m.extend([1]);
      if (!lg.every(Number.isFinite)) throw new Error('WebGPU self-check produced non-finite values');
      m.reset();
      if (m.failure) throw new Error(m.failure);
      return m;
    } catch (e) {
      m.dispose();
      throw e;
    }
  }

  private buffer(size: number, usage: number, data?: ArrayBufferView): GPUBuffer {
    const b = this.dev.createBuffer({ size: Math.max(16, (size + 3) & ~3), usage, mappedAtCreation: !!data });
    if (data) {
      new Uint8Array(b.getMappedRange()).set(new Uint8Array(data.buffer, data.byteOffset, data.byteLength));
      b.unmap();
    }
    this.owned.push(b);
    return b;
  }

  private async build(tensors: Tensor2Entry[], stream: Uint8Array): Promise<void> {
    const c = this.c, W = c.width, F = c.ffn, half = c.head_dim / 2;
    const byName = new Map(tensors.map((e) => [e.name, e]));
    const get = (n: string) => { const e = byName.get(n); if (!e) throw new Error(`missing tensor ${n}`); return e; };
    const groups = new Set(tensors.filter((e) => e.encoding === 'int4g').map((e) => e.group));
    if (groups.size > 1) throw new Error('mixed int4 group sizes');
    const G = groups.size ? [...groups][0]! : 32;
    const bytes = (off: number, n: number) => stream.subarray(off, off + n);
    const vec = (n: string) => {
      const e = get(n);
      if (e.encoding !== 'f32' || e.shape.length !== 1) throw new Error(`${n} must be a float32 vector`);
      return this.buffer(e.data_bytes, U.STORAGE, bytes(e.offset, e.data_bytes));
    };
    const mat = (n: string, add = 0, oneT = 0): Mat => {
      const e = get(n);
      if (e.encoding === 'f32') throw new Error('WebGPU path needs quantised matrices');
      const [R, C] = e.shape;
      return {
        R, C, enc: e.encoding,
        w: this.buffer(e.data_bytes, U.STORAGE, bytes(e.offset, e.data_bytes)),
        s: this.buffer(e.scale_bytes!, U.STORAGE, bytes(e.scale_offset!, e.scale_bytes!)),
        dims: this.buffer(16, U.UNIFORM, new Uint32Array([R, C, add, oneT])),
      };
    };
    const consts = { W, G, HD: c.head_dim, CTX: c.context, FF: F, EPS: c.norm_eps };
    // explicit layouts: 'auto' layouts drop bindings that override constants make unused
    const layout = (kinds: string) => this.dev.createPipelineLayout({
      bindGroupLayouts: [this.dev.createBindGroupLayout({
        entries: [...kinds].map((k, binding) => ({
          binding, visibility: 0x4 /* COMPUTE */,
          buffer: { type: k === 'u' ? 'uniform' : k === 'r' ? 'read-only-storage' : 'storage' } as GPUBufferBindingLayout,
        })),
      })],
    });
    const make = async (code: string, kinds: string, names: (keyof typeof consts)[], extra: Record<string, number> = {}) =>
      this.dev.createComputePipelineAsync({
        layout: layout(kinds),
        compute: {
          module: this.dev.createShaderModule({ code }),
          entryPoint: 'main',
          constants: { ...Object.fromEntries(names.map((k) => [k, consts[k]])), ...extra },
        },
      });
    this.embed = mat('embed.weight', 0, 1);
    const e4 = this.embed.enc === 'int4g';
    const [embed, rms, rmsFinal, mm8, mm4, rope, attn, swiglu] = await Promise.all([
      make(embedShader(e4), 'urrrw', ['W', 'G']),
      make(rmsShader(), 'urrw', ['W', 'EPS'], { FINAL: 0 }),
      make(rmsShader(), 'urrw', ['W', 'EPS'], { FINAL: 1 }),
      make(matShader(false), 'uurrrw', ['G']),
      make(matShader(true), 'uurrrw', ['G']),
      make(ropeShader(), 'uwrrwwr', ['W', 'HD', 'CTX']),
      make(attnShader(), 'urrrw', ['W', 'HD', 'CTX']),
      make(swigluShader(), 'uwr', ['FF']),
    ]);
    this.pipes = { embed, rms, rmsFinal, mm8, mm4, rope, attn, swiglu };

    // activations
    const B = this.bufs;
    B.run = this.buffer(16, U.UNIFORM | U.COPY_DST);
    B.ids = this.buffer(MAX_T * 4, U.STORAGE | U.COPY_DST);
    for (const n of ['x', 'h', 'q', 'k', 'v', 'att']) B[n] = this.buffer(MAX_T * W * 4, U.STORAGE);
    B.f1 = this.buffer(MAX_T * F * 4, U.STORAGE);
    B.f3 = this.buffer(MAX_T * F * 4, U.STORAGE);
    B.logits = this.buffer(c.vocab * 4, U.STORAGE | U.COPY_SRC);
    B.stage = this.buffer(c.vocab * 4, U.MAP_READ | U.COPY_DST);
    const cs = new Float32Array(2 * c.context * half);
    for (let p = 0; p < c.context; p++) {
      for (let i = 0; i < half; i++) {
        // the same float32 rounding as model2.ts and PyTorch
        const inv = Math.fround(1 / Math.fround(c.rope_theta ** Math.fround((2 * i) / c.head_dim)));
        const ang = Math.fround(p * inv);
        cs[p * half + i] = Math.cos(ang);
        cs[c.context * half + p * half + i] = Math.sin(ang);
      }
    }
    B.cs = this.buffer(cs.byteLength, U.STORAGE, cs);

    const bg = (pipe: GPUComputePipeline, list: GPUBuffer[]) => this.dev.createBindGroup({
      layout: pipe.getBindGroupLayout(0),
      entries: list.map((buffer, binding) => ({ binding, resource: { buffer } })),
    });
    const mm = (m: Mat, xin: GPUBuffer, out: GPUBuffer) => {
      const pipe = m.enc === 'int4g' ? 'mm4' : 'mm8';
      return { pipe, bg: bg(this.pipes[pipe], [B.run, m.dims, m.w, m.s, xin, out]) };
    };
    const plan: typeof this.plan = [];
    plan.push({ pipe: 'embed', bg: bg(embed, [B.run, B.ids, this.embed.w, this.embed.s, B.x]), x: 'T', y: 1 });
    for (let l = 0; l < c.layers; l++) {
      const p = `blocks.${l}.`;
      const kc = this.buffer(c.context * W * 4, U.STORAGE), vc = this.buffer(c.context * W * 4, U.STORAGE);
      const n1 = vec(p + 'attn_norm.weight'), n2 = vec(p + 'ffn_norm.weight');
      const wq = mat(p + 'wq.weight'), wk = mat(p + 'wk.weight'), wv = mat(p + 'wv.weight'), wo = mat(p + 'wo.weight', 1);
      const w1 = mat(p + 'w1.weight'), w3 = mat(p + 'w3.weight'), w2 = mat(p + 'w2.weight', 1);
      plan.push({ pipe: 'rms', bg: bg(rms, [B.run, B.x, n1, B.h]), x: 'T', y: 1 });
      plan.push({ ...mm(wq, B.h, B.q), x: W, y: 'ty' });
      plan.push({ ...mm(wk, B.h, B.k), x: W, y: 'ty' });
      plan.push({ ...mm(wv, B.h, B.v), x: W, y: 'ty' });
      plan.push({ pipe: 'rope', bg: bg(rope, [B.run, B.q, B.k, B.v, kc, vc, B.cs]), x: 'T', y: c.heads });
      plan.push({ pipe: 'attn', bg: bg(attn, [B.run, B.q, kc, vc, B.att]), x: 'T', y: c.heads });
      plan.push({ ...mm(wo, B.att, B.x), x: W, y: 'ty' });
      plan.push({ pipe: 'rms', bg: bg(rms, [B.run, B.x, n2, B.h]), x: 'T', y: 1 });
      plan.push({ ...mm(w1, B.h, B.f1), x: F, y: 'ty' });
      plan.push({ ...mm(w3, B.h, B.f3), x: F, y: 'ty' });
      plan.push({ pipe: 'swiglu', bg: bg(swiglu, [B.run, B.f1, B.f3]), x: 'ffT', y: 1 });
      plan.push({ ...mm(w2, B.f1, B.x), x: W, y: 'ty' });
    }
    this.plan = plan;
    const norm = vec('norm.weight');
    this.finalPlan = [
      { pipe: 'rmsFinal', bg: bg(rmsFinal, [B.run, B.x, norm, B.h]), x: 1, y: 1 },
      { ...mm(this.embed, B.h, B.logits), x: c.vocab, y: 1 },
    ];
  }

  reset(): void { this.cached.length = 0; }

  reuse(ids: number[]): number {
    let n = 0;
    while (n < this.cached.length && n < ids.length && this.cached[n] === ids[n]) n++;
    if (n === ids.length && n > 0) n--;
    this.cached.length = n;
    return n;
  }

  private check(): void {
    if (this.failure) throw new Error(this.failure);
  }

  /** Submit one block of up to MAX_T tokens (and optionally the logits of its last token). */
  private submit(ids: number[], withLogits: boolean): void {
    this.check();
    const n = ids.length, p0 = this.cached.length;
    if (p0 + n > this.c.context) throw new Error('context full');
    const q = this.dev.queue;
    q.writeBuffer(this.bufs.run, 0, new Uint32Array([n, p0, n - 1, 0]));
    q.writeBuffer(this.bufs.ids, 0, new Uint32Array(ids));
    const enc = this.dev.createCommandEncoder();
    const pass = enc.beginComputePass();
    const ty = Math.ceil(n / TT), ffT = Math.ceil((n * this.c.ffn) / 256);
    for (const s of this.plan) {
      pass.setPipeline(this.pipes[s.pipe]);
      pass.setBindGroup(0, s.bg);
      pass.dispatchWorkgroups(s.x === 'T' ? n : s.x === 'ffT' ? ffT : s.x, s.y === 'ty' ? ty : s.y);
    }
    if (withLogits) this.encodeFinal(pass);
    pass.end();
    if (withLogits) enc.copyBufferToBuffer(this.bufs.logits, 0, this.bufs.stage, 0, this.c.vocab * 4);
    q.submit([enc.finish()]);
    for (const id of ids) this.cached.push(id);
  }

  private encodeFinal(pass: GPUComputePassEncoder): void {
    for (const s of this.finalPlan) {
      pass.setPipeline(this.pipes[s.pipe]);
      pass.setBindGroup(0, s.bg);
      pass.dispatchWorkgroups(s.x, s.y);
    }
  }

  private async read(): Promise<Float32Array> {
    const st = this.bufs.stage;
    await st.mapAsync(U.MAP_READ);
    const out = new Float32Array(st.getMappedRange().slice(0));
    st.unmap();
    this.check();
    return out;
  }

  private serial<T>(f: () => Promise<T>): Promise<T> {
    const r = this.busy.then(f, f);
    this.busy = r.catch(() => undefined);
    return r;
  }

  prefill(ids: number[]): Promise<void> {
    return this.serial(async () => {
      for (let i = 0; i < ids.length; i += MAX_T) this.submit(ids.slice(i, i + MAX_T), false);
    });
  }

  finalLogits(): Promise<Float32Array> {
    return this.serial(async () => {
      this.check();
      const enc = this.dev.createCommandEncoder();
      const pass = enc.beginComputePass();
      this.encodeFinal(pass);
      pass.end();
      enc.copyBufferToBuffer(this.bufs.logits, 0, this.bufs.stage, 0, this.c.vocab * 4);
      this.dev.queue.submit([enc.finish()]);
      return this.read();
    });
  }

  extend(ids: number[]): Promise<Float32Array> {
    return this.serial(async () => {
      for (let i = 0; i < ids.length; i += MAX_T) {
        const part = ids.slice(i, i + MAX_T);
        this.submit(part, i + MAX_T >= ids.length);
      }
      return this.read();
    });
  }

  step(id: number, wantLogits = true): Promise<Float32Array | null> {
    return this.serial(async () => {
      this.submit([id], wantLogits);
      return wantLogits ? this.read() : null;
    });
  }

  /** Simulate a lost device (used by the browser tests of the fallback). */
  loseForTest(): void { this.dev.destroy(); }

  dispose(): void {
    for (const b of this.owned) b.destroy();
    this.owned.length = 0;
    this.failure ??= 'disposed';
    this.dev.destroy();
  }
}
