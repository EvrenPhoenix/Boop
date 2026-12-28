// Measures the Boop 2 (browser format 4) engine inside Chromium on the machine running the script, and checks that
// its greedy replies match the Python evaluator's for the same prompts.
//
//   node scripts/bench-v4.mjs --dir <export folder> --manifest <file> [--prompts prompts.json]
//        [--expected expected.json] [--backend wasm|webgpu] [--out report.json]
//
// prompts.json is a list of chats, each a list of {role, text}; expected.json the matching list of Python greedy
// replies. It loads the app's own loader and generator (src/engine/host2.ts), so it times what the app runs.
import { execSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { cpus, totalmem } from 'node:os';
import { resolve } from 'node:path';
import { chromium } from '@playwright/test';
import { createServer } from 'vite';

const arg = (name, fallback = null) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : fallback;
};
const dir = resolve(arg('dir'));
const manifestName = arg('manifest');
const backend = arg('backend', 'wasm');
const prompts = arg('prompts') ? JSON.parse(readFileSync(arg('prompts'), 'utf8'))
  : [[{ role: 'user', text: 'Hello, what is your name?' }], [{ role: 'user', text: 'Tell me about the sea.' }]];
const expected = arg('expected') ? JSON.parse(readFileSync(arg('expected'), 'utf8')) : null;

const server = await createServer({ server: { port: 0, strictPort: false }, logLevel: 'error' });
await server.listen();
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch({
  ...(process.env.PLAYWRIGHT_CHROMIUM_PATH ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH } : {}),
  args: backend === 'webgpu' ? ['--enable-unsafe-webgpu', '--enable-features=Vulkan', '--use-angle=vulkan'] : [],
});

// Peak resident memory of the browser's processes, sampled while the model loads and answers (Linux only).
let peakKb = 0;
const sample = () => {
  try {
    const rows = execSync('ps -eo rss=,args=', { encoding: 'utf8', maxBuffer: 1 << 24 }).split('\n');
    const kb = rows.filter((r) => /chrom(e|ium)|headless_shell/.test(r) && /--type=(renderer|gpu-process)/.test(r))
      .reduce((t, r) => t + Number(r.trim().split(/\s+/)[0]), 0);
    peakKb = Math.max(peakKb, kb);
  } catch { /* not Linux */ }
};

try {
  const context = await browser.newContext({ serviceWorkers: 'block' });
  await context.route('**/__m/**', (route) => {
    const name = new URL(route.request().url()).pathname.split('/__m/')[1];
    route.fulfill({ body: readFileSync(resolve(dir, name)), contentType: name.endsWith('.json') ? 'application/json' : 'application/octet-stream' });
  });
  const page = await context.newPage();
  await page.goto(url);
  sample();
  const idleKb = peakKb;
  const timer = setInterval(sample, 500);
  const loaded = await page.evaluate(async ([name, want]) => {
    const host = await import('/src/engine/host2.ts');
    const manifestUrl = new URL(`__m/${name}`, location.href).href;
    const manifest = await (await fetch(manifestUrl)).json();
    const t0 = performance.now();
    const L = await host.loadV4(manifest.model, manifestUrl, manifest, new AbortController().signal, () => {}, want);
    globalThis.boop = { host, L, manifest };
    return { loadMs: performance.now() - t0, backend: L.backend, gpuNote: L.gpuNote ?? null, parameters: L.parameterCount,
      weightsBytes: manifest.total_bytes, encoding: manifest.encoding, userAgent: navigator.userAgent };
  }, [manifestName, backend]);
  console.log('loaded', JSON.stringify(loaded));
  const rows = [];
  for (let i = 0; i < prompts.length; i++) {
    const r = await page.evaluate(async (turns) => {
      const { host, L } = globalThis.boop;
      const t0 = performance.now();
      const it = host.generateV4(L, turns, { temperature: 0, topK: 1, maxNewChars: 600, seed: 1, stopAtNewline: false },
        () => false, () => Promise.resolve());
      let text = '', step = await it.next();
      while (!step.done) { text += step.value; step = await it.next(); }
      return { text, ms: performance.now() - t0, prefillMs: step.value.prefillMs, tokens: step.value.tokens, reason: step.value.reason };
    }, prompts[i]);
    rows.push(r);
    if (i % 10 === 9) console.log(`${i + 1}/${prompts.length}`);
  }
  clearInterval(timer);
  sample();
  const median = (xs) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];
  const speeds = rows.filter((r) => r.tokens >= 5).map((r) => r.tokens / Math.max(1e-9, (r.ms - r.prefillMs) / 1000));
  const same = expected ? rows.map((r, i) => r.text.trim() === String(expected[i]).trim()) : null;
  const report = {
    date: new Date().toISOString().slice(0, 10),
    engine: "Boop 2 web engine (src/engine/host2.ts) in Chromium",
    host: { cpu: cpus()[0]?.model ?? 'unknown', threads: cpus().length, memoryGiB: +(totalmem() / 2 ** 30).toFixed(1) },
    ...loaded,
    prompts: rows.length,
    medianDecodeTokensPerSecond: speeds.length ? +median(speeds).toFixed(1) : null,
    medianPrefillMs: +median(rows.map((r) => r.prefillMs)).toFixed(0),
    medianReplyMs: +median(rows.map((r) => r.ms)).toFixed(0),
    peakBrowserRssMiB: peakKb ? +(peakKb / 1024).toFixed(0) : null,
    idleBrowserRssMiB: idleKb ? +(idleKb / 1024).toFixed(0) : null,
    identicalGreedyReplies: same ? +(same.filter(Boolean).length / same.length).toFixed(3) : null,
    differences: same ? rows.map((r, i) => (same[i] ? null : { prompt: i, browser: r.text.slice(0, 200), python: String(expected[i]).slice(0, 200) })).filter(Boolean) : null,
    replies: rows.map((r) => r.text),
  };
  console.log(JSON.stringify({ ...report, replies: undefined, differences: report.differences?.slice(0, 5) }, null, 2));
  if (arg('out')) writeFileSync(arg('out'), JSON.stringify(report, null, 2) + '\n');
} finally {
  await browser.close();
  await server.close();
}
