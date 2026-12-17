// Measures Boop's browser engine inside Chromium, on the machine running the script.
//
//   npm run bench                 # prints the results
//   npm run bench -- --out FILE   # also writes them as JSON
//
// It starts the Vite dev server, loads the real exported weights and times three things:
//   * prefill of a full context window in chunks (what the app does since Boop-1.6), and one
//     token at a time (what it did before), both into the key/value cache;
//   * one cached generation step (what the app does for every new token);
//   * a full-window recompute per token (what an export without a key/value cache would need).
import { writeFileSync } from 'node:fs';
import { cpus } from 'node:os';
import { chromium } from '@playwright/test';
import { createServer } from 'vite';

const outIndex = process.argv.indexOf('--out');
const outFile = outIndex > -1 ? process.argv[outIndex + 1] : null;
const modelId = process.env.BOOP_MODEL ?? 'boop-1';

const server = await createServer({ server: { port: 0, strictPort: false }, logLevel: 'error' });
await server.listen();
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch(process.env.PLAYWRIGHT_CHROMIUM_PATH ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH } : {});

try {
  const page = await browser.newPage();
  await page.goto(url);
  const result = await page.evaluate(async (id) => {
    const manifest = await (await fetch(`/models/${id}/manifest.json`)).json();
    const buffer = await (await fetch(`/models/${id}/${manifest.weights.file}`)).arrayBuffer();
    const model = manifest.tokenizer.type === 'byte-bpe'
      ? new (await import('/src/engine/model17.ts')).SwiGLUModel(manifest, buffer)
      : new (await import('/src/engine/model.ts')).BoopModel(manifest, buffer);
    // Count backing buffers once, even when several tensors share a buffer.
    const buffers = new Set();
    function collect(item) {
      if (ArrayBuffer.isView(item)) buffers.add(item.buffer);
      else if (item && typeof item === 'object') Object.values(item).forEach(collect);
    }
    collect(model);
    const engineBytes = [...buffers].reduce((total, buf) => total + buf.byteLength, 0);
    const block = manifest.config.block_size;
    const ids = Array.from({ length: block }, (_, i) => 1 + (i * 7) % (manifest.config.vocab_size - 1));
    const median = (xs) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];

    // Warm up the JIT.
    for (let i = 0; i < 3; i++) { model.reset(); model.prefill(ids.slice(0, 64)); }

    const prefill = [];
    for (let r = 0; r < 5; r++) {
      model.reset();
      const t = performance.now();
      model.prefill(ids);
      prefill.push(performance.now() - t);
    }

    const stepwise = [];
    for (let r = 0; r < 3; r++) {
      model.reset();
      const t = performance.now();
      for (const id of ids) model.step(id);
      stepwise.push(performance.now() - t);
    }

    const steps = [];
    for (let r = 0; r < 5; r++) {
      model.reset();
      model.prefill(ids.slice(0, 128));
      const t = performance.now();
      for (let i = 0; i < 64; i++) model.step(ids[128 + i]);
      steps.push((performance.now() - t) / 64);
    }

    const prefillMs = median(prefill);
    const stepMs = median(steps);
    return {
      parameters: model.parameterCount, engineBytes,
      blockSize: block,
      prefillFullWindowMs: +prefillMs.toFixed(1),
      prefillOneTokenAtATimeMs: +median(stepwise).toFixed(1),
      cachedStepMs: +stepMs.toFixed(3),
      cachedTokensPerSecond: Math.round(1000 / stepMs),
      // Without a cache every new token re-runs the whole window.
      recomputePerTokenMs: +prefillMs.toFixed(1),
      recomputeTokensPerSecond: +(1000 / prefillMs).toFixed(1),
      speedup: Math.round(prefillMs / stepMs),
      weightsFileBytes: buffer.byteLength,
      userAgent: navigator.userAgent,
    };
  }, modelId);

  const report = {
    model: modelId,
    date: new Date().toISOString().slice(0, 10),
    engine: 'Boop TypeScript engine (main thread, single core, float32)',
    host: { cpu: cpus()[0]?.model ?? 'unknown', cores: cpus().length },
    ...result,
    notes: 'recompute* figures are an estimate: one full-window pass per token, timed with this engine. '
      + 'A batched matrix-matrix implementation (for example ONNX Runtime Web with SIMD) would do the same arithmetic faster, '
      + 'but still about block_size times more of it than a cached step.',
  };
  console.log(JSON.stringify(report, null, 2));
  if (outFile) writeFileSync(outFile, JSON.stringify(report, null, 2) + '\n');
} finally {
  await browser.close();
  await server.close();
}
