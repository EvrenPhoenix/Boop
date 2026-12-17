/**
 * The engine host: loads a model and runs generations, talking to the app
 * through messages. It runs inside a Web Worker (worker.ts) so the page stays
 * responsive, or on the main thread if workers are unavailable (client.ts).
 *
 * Everything happens locally: the only network requests are for the model's
 * own files, from the same site as the app.
 */

import { BPETokenizer } from './bpe';
import { BoopModel } from './model';
import { SwiGLUModel } from './model17';
import { GenerationSession, type SessionModel, type SessionTokenizer } from './session';
import { CharTokenizer } from './tokenizer';
import { type BackendChoice, generateV4, loadV4, type Loaded2 } from './host2';
import type { GpuBoop2Model } from './gpu2';
import type { BrowserManifest, HostEvent, HostRequest, ManifestV4 } from './types';

const CACHE_NAME = 'boop-models-v1';

interface Loaded {
  modelId: string;
  model: SessionModel & { parameterCount: number };
  tok: SessionTokenizer;
}

/** Yield to the event loop quickly (lets 'stop' messages arrive mid-generation). */
function yieldNow(): Promise<void> {
  if (typeof MessageChannel !== 'undefined') {
    return new Promise((resolve) => {
      const ch = new MessageChannel();
      ch.port1.onmessage = () => {
        ch.port1.close();
        resolve();
      };
      ch.port2.postMessage(0);
    });
  }
  return new Promise((resolve) => setTimeout(resolve, 0));
}

async function sha256Hex(buf: ArrayBuffer): Promise<string | null> {
  if (typeof crypto === 'undefined' || !crypto.subtle) return null; // insecure context: skip
  const d = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(d), (b) => b.toString(16).padStart(2, '0')).join('');
}

async function openCache(): Promise<Cache | null> {
  try {
    return typeof caches !== 'undefined' ? await caches.open(CACHE_NAME) : null;
  } catch {
    return null; // e.g. private browsing modes that disable Cache Storage
  }
}

export function createHost(post: (e: HostEvent) => void) {
  let loadVersion = 0;
  let loaded: Loaded | null = null;
  let loaded2: Loaded2 | null = null;
  let abort: AbortController | null = null;
  let loading: Promise<void> | null = null;
  const stopRequested = new Set<string>();
  let busy = false;
  let current: { modelId: string; manifestUrl: string } | null = null;
  let prefer: BackendChoice = 'auto';

  /** The WebGPU engine failed (device lost or an error): rebuild the model on WebAssembly. */
  function fallbackToWasm(why: string) {
    if (!loaded2 || loaded2.backend !== 'webgpu' || !current) return;
    const { modelId, manifestUrl } = current;
    loaded2.model.dispose?.();
    loaded2 = null;
    prefer = 'wasm';
    post({ type: 'reloading', modelId, message: why });
    const version = ++loadVersion;
    loading = load(modelId, manifestUrl, version)
      .catch((err: Error) => {
        if (version === loadVersion) post({ type: 'error', modelId, message: err.message, recoverable: true });
      })
      .finally(() => {
        if (version === loadVersion) loading = null;
      });
  }

  async function fetchWeights(url: string, expectedBytes: number, sha: string, modelId: string): Promise<{ buf: ArrayBuffer; fromCache: boolean; stored: boolean }> {
    const cache = await openCache();
    const key = `${url}?sha256=${sha}`;
    if (cache) {
      const hit = await cache.match(key);
      if (hit) {
        const buf = await hit.arrayBuffer();
        if (buf.byteLength === expectedBytes && await sha256Hex(buf) === sha) return { buf, fromCache: true, stored: true };
        await cache.delete(key);
      }
    }
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Could not download the model weights (HTTP ${res.status}).`);
    let buf: ArrayBuffer;
    if (res.body) {
      const reader = res.body.getReader();
      const chunks: Uint8Array[] = [];
      let got = 0;
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        chunks.push(value);
        got += value.byteLength;
        post({ type: 'progress', modelId, loaded: Math.min(got, expectedBytes), total: expectedBytes, phase: 'weights' });
      }
      const all = new Uint8Array(got);
      let o = 0;
      for (const c of chunks) {
        all.set(c, o);
        o += c.byteLength;
      }
      buf = all.buffer;
    } else {
      buf = await res.arrayBuffer();
    }
    if (buf.byteLength !== expectedBytes) {
      throw new Error(`The model download was incomplete (${buf.byteLength} of ${expectedBytes} bytes).`);
    }
    post({ type: 'progress', modelId, loaded: expectedBytes, total: expectedBytes, phase: 'verifying' });
    const digest = await sha256Hex(buf);
    if (digest !== null && digest !== sha) {
      throw new Error('The model file failed its integrity check. It may be corrupted or out of date.');
    }
    let stored = false;
    if (cache) {
      try {
        await cache.put(key, new Response(buf.slice(0), { headers: { 'Content-Type': 'application/octet-stream' } }));
        stored = true;
      } catch {
        /* storage full or unavailable: fine, we just won't cache */
      }
    }
    return { buf, fromCache: false, stored };
  }

  async function load(modelId: string, manifestUrl: string, version: number) {
    const t0 = performance.now();
    post({ type: 'progress', modelId, loaded: 0, total: 1, phase: 'manifest' });
    const res = await fetch(manifestUrl, { cache: 'no-cache' });
    if (!res.ok) throw new Error(`Could not load the model description (HTTP ${res.status}).`);
    const raw = await res.json();
    if (raw.format_version === 4) {
      abort = new AbortController();
      const r = await loadV4(modelId, manifestUrl, raw as ManifestV4, abort.signal, post, prefer);
      if (version !== loadVersion) {
        r.model.dispose?.();
        return;
      }
      loaded2 = r;
      if (r.backend === 'webgpu') (r.model as GpuBoop2Model).onLost = (why) => { if (!busy) fallbackToWasm(why); };
      post({ type: 'ready', modelId, parameters: r.parameterCount, fromCache: r.fromCache, loadMs: performance.now() - t0,
        stored: r.stored, backend: r.backend, note: r.gpuNote });
      return;
    }
    const manifest = raw as BrowserManifest;
    const valid = (manifest.formatVersion === 1 && manifest.tokenizer.type === 'char' && !manifest.config.architecture)
      || (manifest.formatVersion === 2 && manifest.tokenizer.type === 'word-char' && manifest.config.architecture === 'rotary-pointer')
      || (manifest.formatVersion === 3 && manifest.tokenizer.type === 'byte-bpe' && manifest.config.architecture === 'rotary-swiglu-pointer');
    if (manifest.format !== 'boop-browser-weights' || !valid || manifest.model.id !== modelId) {
      throw new Error('This model uses a format this version of the app does not understand. Try reloading the page.');
    }
    const weightsUrl = new URL(manifest.weights.file, new URL(manifestUrl, self.location.href)).href;
    const { buf, fromCache, stored } = await fetchWeights(weightsUrl, manifest.weights.bytes, manifest.weights.sha256, modelId);
    if (version !== loadVersion) return;
    post({ type: 'progress', modelId, loaded: 1, total: 1, phase: 'building' });
    const t = manifest.tokenizer;
    const model = t.type === 'byte-bpe' ? new SwiGLUModel(manifest, buf) : new BoopModel(manifest, buf);
    const tok = t.type === 'byte-bpe' ? new BPETokenizer(t.merges) : new CharTokenizer(t.chars, t.type);
    loaded = { modelId, model, tok };
    post({ type: 'ready', modelId, parameters: model.parameterCount, fromCache, loadMs: performance.now() - t0, stored });
  }

  async function generate2(id: string, req: Extract<HostRequest, { type: 'generate' }>) {
    if (busy) {
      post({ type: 'error', id, message: 'Boop is still answering. Stop it first or wait a moment.', recoverable: true });
      return;
    }
    busy = true;
    const t0 = performance.now();
    try {
      const it = generateV4(loaded2!, req.turns ?? [{ role: 'user', text: req.prompt }], req.params, () => stopRequested.has(id), yieldNow);
      let pending = '';
      let slice = performance.now();
      let r = await it.next();
      while (!r.done) {
        pending += r.value;
        if (performance.now() - slice > 12) {
          post({ type: 'token', id, text: pending });
          pending = '';
          slice = performance.now();
        }
        r = await it.next();
      }
      if (pending) post({ type: 'token', id, text: pending });
      post({ type: 'done', id, reason: r.value.reason, chars: r.value.chars, ms: performance.now() - t0, prefillMs: r.value.prefillMs });
    } catch (err) {
      loaded2?.model.reset(); // never reuse a cache left half-written
      const gpu = loaded2?.backend === 'webgpu';
      post({ type: 'error', id, recoverable: true, message: gpu
        ? 'The graphics processor stopped responding, so Boop is switching to its processor engine. Try again in a moment.'
        : `Generation failed: ${(err as Error).message}` });
      busy = false;
      if (gpu) fallbackToWasm((err as Error).message);
    } finally {
      busy = false;
      stopRequested.delete(id);
    }
  }

  async function generate(id: string, prompt: string, params: Extract<HostRequest, { type: 'generate' }>['params']) {
    if (!loaded) {
      post({ type: 'error', id, message: 'The model is not loaded yet.', recoverable: true });
      return;
    }
    if (busy) {
      post({ type: 'error', id, message: 'Boop is still answering. Stop it first or wait a moment.', recoverable: true });
      return;
    }
    busy = true;
    try {
      const t0 = performance.now();
      const session = new GenerationSession(loaded.model, loaded.tok, prompt, params);
      async function prefill() {
        let lastYield = performance.now();
        for (const _ of session.prefill()) {
          if (performance.now() - lastYield > 20) {
            await yieldNow();
            if (stopRequested.has(id)) break;
            lastYield = performance.now();
          }
        }
      }
      await prefill();
      const prefillMs = performance.now() - t0;
      let sliceStart = performance.now();
      let pending = '';
      for (;;) {
        if (session.needsPrefill && !stopRequested.has(id)) await prefill();
        if (stopRequested.has(id)) {
          session.stop();
          break;
        }
        const ch = session.next();
        if (ch === null) break;
        pending += ch;
        // Send characters in small batches and yield regularly so 'stop' is noticed promptly
        if (performance.now() - sliceStart > 12) {
          post({ type: 'token', id, text: pending });
          pending = '';
          await yieldNow();
          sliceStart = performance.now();
        }
      }
      if (pending) post({ type: 'token', id, text: pending });
      post({ type: 'done', id, reason: session.reason ?? 'stopped', chars: session.chars,
        ms: performance.now() - t0, prefillMs });
    } catch (err) {
      post({ type: 'error', id, message: `Generation failed: ${(err as Error).message}`, recoverable: true });
    } finally {
      busy = false;
      stopRequested.delete(id);
    }
  }

  return {
    handle(msg: HostRequest): void {
      switch (msg.type) {
        case 'load':
          if (loaded?.modelId === msg.modelId) {
            post({ type: 'ready', modelId: msg.modelId, parameters: loaded.model.parameterCount, fromCache: true, loadMs: 0 });
            return;
          }
          if (loaded2?.modelId === msg.modelId) {
            post({ type: 'ready', modelId: msg.modelId, parameters: loaded2.parameterCount, fromCache: true, loadMs: 0, backend: loaded2.backend });
            return;
          }
          abort?.abort();
          loaded = null;
          loaded2?.model.dispose?.();
          loaded2 = null; // only one model in memory at a time
          current = { modelId: msg.modelId, manifestUrl: msg.manifestUrl };
          if (msg.backend) prefer = msg.backend;
          const version = ++loadVersion;
          loading = load(msg.modelId, msg.manifestUrl, version)
            .catch((err: Error) => {
              if (version === loadVersion) post({ type: 'error', modelId: msg.modelId, message: err.message, recoverable: true });
            })
            .finally(() => {
              if (version === loadVersion) loading = null;
            });
          break;
        case 'generate':
          void (loading ?? Promise.resolve()).then(() => (loaded2 ? generate2(msg.id, msg) : generate(msg.id, msg.prompt, msg.params)));
          break;
        case 'cancel-load':
          abort?.abort();
          loadVersion++;
          loading = null;
          post({ type: 'error', modelId: msg.modelId, message: 'Download cancelled.', recoverable: true });
          break;
        case 'stop':
          stopRequested.add(msg.id);
          break;
        case 'simulate-gpu-loss':
          if (loaded2?.backend === 'webgpu') (loaded2.model as GpuBoop2Model).loseForTest();
          break;
      }
    },
  };
}
