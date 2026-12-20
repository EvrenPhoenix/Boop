/**
 * Format version 4 (Boop 2) loading and chat generation for the engine host.
 *
 * Loading: the tokeniser and every weight shard are fetched from the same origin, checked against
 * their SHA-256 in the manifest, and cached one by one (so an interrupted download resumes from the
 * last complete shard). A shard or cache entry that fails its check is deleted and fetched again
 * once; a second failure is reported. Nothing is decoded before every byte is verified.
 *
 * Generation: the chat is encoded with the model's template; whole earliest turns are dropped until
 * the prompt plus the reply budget fits the context; the cached prefix shared with the previous
 * prompt is reused; tokens are sampled with the shared mulberry32 sampler and streamed as UTF-8.
 */

import { Bpe2Tokenizer, type Bpe2File } from './bpe2';
import { type Engine2, GpuBoop2Model, requestGpu } from './gpu2';
import { arenaBytes, Boop2Model, readTensor, SimdArena, type QMatrix } from './model2';
import { Mulberry32, repetitionPenalty, sample } from './sampler';
import type { ChatTurn, GenerateParams, HostEvent, ManifestV4, StopReason } from './types';

export const CACHE_NAME = 'boop-models-v1';

export async function sha256Hex(buf: ArrayBuffer | Uint8Array): Promise<string | null> {
  if (typeof crypto === 'undefined' || !crypto.subtle) return null;
  const d = await crypto.subtle.digest('SHA-256', buf as BufferSource);
  return Array.from(new Uint8Array(d), (b) => b.toString(16).padStart(2, '0')).join('');
}

async function openCache(): Promise<Cache | null> {
  try {
    return typeof caches !== 'undefined' ? await caches.open(CACHE_NAME) : null;
  } catch {
    return null;
  }
}

export interface Loaded2 {
  modelId: string;
  model: Engine2;
  tok: Bpe2Tokenizer;
  manifest: ManifestV4;
  parameterCount: number;
  backend?: string;
}

/** Fetch one verified file, from Cache Storage when possible. Returns bytes and whether cached. */
async function fetchVerified(url: string, bytes: number, sha: string, signal: AbortSignal,
  onBytes: (n: number) => void): Promise<{ data: Uint8Array; cached: boolean; stored: boolean }> {
  const cache = await openCache();
  const key = `${url}?sha256=${sha}`;
  if (cache) {
    const hit = await cache.match(key);
    if (hit) {
      const data = new Uint8Array(await hit.arrayBuffer());
      if (data.byteLength === bytes && (await sha256Hex(data)) === sha) {
        onBytes(bytes);
        return { data, cached: true, stored: true };
      }
      await cache.delete(key); // stale or corrupt entry: fetch again
    }
  }
  for (let attempt = 0; ; attempt++) {
    const res = await fetch(url, { signal, cache: 'no-store' });
    if (!res.ok) throw new Error(`Could not download ${url.split('/').pop()} (HTTP ${res.status}).`);
    const data = new Uint8Array(bytes);
    let got = 0;
    if (res.body) {
      const reader = res.body.getReader();
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        if (got + value.byteLength > bytes) throw new Error('A model file was larger than expected.');
        data.set(value, got);
        got += value.byteLength;
        onBytes(value.byteLength);
      }
    } else {
      const b = new Uint8Array(await res.arrayBuffer());
      data.set(b.subarray(0, bytes));
      got = b.byteLength;
      onBytes(got);
    }
    const ok = got === bytes && (await sha256Hex(data)) === sha;
    if (!ok) {
      onBytes(-got);
      if (attempt === 0) continue; // one retry for a damaged transfer
      throw new Error('A model file failed its integrity check twice. It may be corrupted or out of date.');
    }
    let stored = false;
    if (cache) {
      try {
        await cache.put(key, new Response(data.slice(), { headers: { 'Content-Type': 'application/octet-stream' } }));
        stored = true;
      } catch {
        /* quota exceeded or storage unavailable: keep going without offline copy */
      }
    }
    return { data, cached: false, stored };
  }
}

/** Below this decoding speed at load, 'auto' prefers the WebAssembly engine. */
const GPU_MIN_TOK_S = 12;

/** 'auto' uses WebGPU on a hardware adapter when every matrix is quantised, else WebAssembly. */
export type BackendChoice = 'auto' | 'webgpu' | 'wasm';

export async function loadV4(modelId: string, manifestUrl: string, manifest: ManifestV4, signal: AbortSignal,
  post: (e: HostEvent) => void, prefer: BackendChoice = 'auto'): Promise<Loaded2 & { fromCache: boolean; stored: boolean; gpuNote?: string }> {
  if (manifest.model !== modelId) throw new Error('The model description does not match the selected model.');
  const base = new URL(manifestUrl, self.location.href);
  const total = manifest.total_bytes + manifest.tokenizer.bytes;
  let done = 0;
  const progress = (n: number) => {
    done += n;
    post({ type: 'progress', modelId, loaded: Math.max(0, Math.min(done, total)), total, phase: 'weights' });
  };
  const t = await fetchVerified(new URL(manifest.tokenizer.file, base).href, manifest.tokenizer.bytes, manifest.tokenizer.sha256, signal, progress);
  const tok = new Bpe2Tokenizer(JSON.parse(new TextDecoder().decode(t.data)) as Bpe2File);
  if (tok.vocabSize !== manifest.config.vocab) throw new Error('The tokeniser does not match the model.');
  const stream = new Uint8Array(manifest.total_bytes);
  let allCached = t.cached;
  let allStored = t.stored;
  for (const s of manifest.shards) {
    if (signal.aborted) throw new DOMException('cancelled', 'AbortError');
    const r = await fetchVerified(new URL(s.file, base).href, s.bytes, s.sha256, signal, progress);
    stream.set(r.data, s.offset);
    allCached &&= r.cached;
    allStored &&= r.stored;
  }
  post({ type: 'progress', modelId, loaded: total, total, phase: 'building' });
  const c = manifest.config;
  const base4 = { modelId, tok, manifest, parameterCount: manifest.parameters, fromCache: allCached, stored: allStored };
  let gpuNote: string | undefined;
  const quantised = manifest.tensors.every((e) => e.shape.length === 1 || e.encoding !== 'f32');
  if (prefer !== 'wasm' && quantised) {
    const dev = await requestGpu(prefer === 'webgpu');
    if (dev) {
      try {
        const model = await GpuBoop2Model.create(dev, c, manifest.tensors, stream);
        if (prefer === 'webgpu') return { ...base4, model, backend: 'webgpu' };
        // a weak or emulated GPU can be slower than the processor: time a few decoding steps
        await model.extend([1, 2, 3, 4]);
        const t0 = performance.now();
        for (let i = 0; i < 8; i++) await model.step(5 + i);
        const tokPerS = 8000 / (performance.now() - t0);
        model.reset();
        if (tokPerS >= GPU_MIN_TOK_S) return { ...base4, model, backend: 'webgpu' };
        model.dispose();
        gpuNote = `WebGPU measured ${tokPerS.toFixed(1)} tokens/s; using WebAssembly`;
      } catch (e) {
        gpuNote = `WebGPU unavailable (${(e as Error).message}); using WebAssembly`;
      }
    }
  }
  const tensors = new Map<string, QMatrix | Float32Array>();
  const arena = SimdArena.supported() ? SimdArena.create(arenaBytes(manifest.tensors), Math.max(c.vocab, c.ffn, c.width)) : null;
  for (const e of manifest.tensors) tensors.set(e.name, readTensor(e, stream, arena));
  const model = new Boop2Model(manifest.config, tensors);
  return { ...base4, model, backend: arena ? 'wasm-simd' : 'js', gpuNote };
}

/** Encode turns, dropping whole earliest exchanges until prompt + reply budget fits the context. */
export function boundedPrompt(tok: Bpe2Tokenizer, turns: ChatTurn[], context: number, replyBudget: number): number[] {
  let start = 0;
  for (;;) {
    const ids = tok.chat(turns.slice(start));
    if (ids.length + replyBudget <= context || start >= turns.length - 1) return ids.slice(-(context - replyBudget));
    start += turns[start].role === 'user' && turns[start + 1]?.role === 'assistant' ? 2 : 1;
  }
}

export async function* generateV4(L: Loaded2, turns: ChatTurn[], params: GenerateParams, shouldStop: () => boolean,
  yieldNow: () => Promise<void>): AsyncGenerator<string, { reason: StopReason; chars: number; prefillMs: number; tokens: number }> {
  const t0 = performance.now();
  const ctx = L.manifest.chat.context;
  const budget = Math.min(256, Math.max(32, Math.ceil(params.maxNewChars / 2)));
  const ids = boundedPrompt(L.tok, turns, ctx, budget);
  const m = L.model;
  const keep = m.reuse(ids);
  let last = performance.now();
  const CHUNK = L.backend === 'webgpu' ? 32 : 16;
  for (let i = keep; i < ids.length; i += CHUNK) {
    await m.prefill(ids.slice(i, Math.min(ids.length, i + CHUNK)));
    await yieldNow();
    if (shouldStop()) {
      m.reset(); // a half-read prompt must not be reused
      return { reason: 'stopped', chars: 0, prefillMs: performance.now() - t0, tokens: 0 };
    }
  }
  let logits: Float32Array | null = await m.finalLogits();
  last = performance.now();
  const prefillMs = performance.now() - t0;
  const rng = new Mulberry32(params.seed);
  const dec = new TextDecoder('utf-8');
  const stops = new Set(L.manifest.chat.stop_ids);
  const penalty = L.manifest.chat.decoding?.rep_penalty ?? 1;
  const exempt = new Set(L.manifest.chat.decoding?.rep_exempt_ids ?? []);
  const generated: number[] = [];
  let chars = 0, tokens = 0;
  let reason: StopReason = 'length';
  while (true) {
    if (shouldStop()) { reason = 'stopped'; break; }
    const adj = repetitionPenalty(logits!, generated, penalty, exempt);
    const next = params.temperature <= 0 ? argmax(adj) : sample(adj, params.temperature, params.topK, rng);
    if (stops.has(next)) { reason = 'end'; await m.step(next, false); break; }
    generated.push(next);
    tokens++;
    const text = dec.decode(L.tok.bytes([next]), { stream: true });
    if (text) { chars += [...text].length; yield text; }
    if (chars >= params.maxNewChars || m.cached.length >= ctx - 1) { reason = 'length'; break; }
    logits = await m.step(next);
    if (performance.now() - last > 30) { await yieldNow(); last = performance.now(); }
  }
  const tail = dec.decode();
  if (tail) yield tail;
  return { reason, chars, prefillMs, tokens };
}

function argmax(a: Float32Array): number {
  let b = 0;
  for (let i = 1; i < a.length; i++) if (a[i] > a[b]) b = i;
  return b;
}
