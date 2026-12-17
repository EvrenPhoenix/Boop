// WebGPU engine tests. Run in Chromium with a software WebGPU adapter (SwiftShader), so they check
// correctness and the fallback path, not speed. Project 'webgpu' in playwright.config.ts.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';
// @ts-expect-error plain ESM helper without types
import { bundle } from '../tests/gpu/build-entry.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const fixtures = resolve(here, '../tests/fixtures/boop2-tiny');
const ref = JSON.parse(readFileSync(resolve(fixtures, 'reference.json'), 'utf8'));

// fixture requests are answered by the test, so keep the app's service worker out of the way
test.use({ serviceWorkers: 'block' });

async function serveFixtures(page: Page) {
  await page.context().route('**/__fx/**', (route) => {
    const name = new URL(route.request().url()).pathname.split('/__fx/')[1];
    route.fulfill({ body: readFileSync(resolve(fixtures, name)), contentType: name.endsWith('.json') ? 'application/json' : 'application/octet-stream' });
  });
}

for (const fmt of ['int8', 'int4']) {
  test(`WebGPU engine matches PyTorch on the ${fmt} fixture`, async ({ page }) => {
    await serveFixtures(page);
    await page.goto('./');
    await page.addScriptTag({ content: await bundle(resolve(here, '../tests/gpu/parity-entry.ts')), type: 'module' });
    await page.waitForFunction(() => 'gpuParity' in globalThis);
    const base = new URL('__fx/', page.url()).href;
    const r = await page.evaluate(([b, f, ids, n]) => (globalThis as any).gpuParity(b, f, ids, n), [base, fmt, ref.prompt_ids, ref.formats[fmt].greedy.length] as const);
    expect(r.error).toBeUndefined();
    const want: number[] = ref.formats[fmt].logits;
    let maxd = 0, maxv = 0;
    for (let i = 0; i < want.length; i++) { maxd = Math.max(maxd, Math.abs(r.logits[i] - want[i])); maxv = Math.max(maxv, Math.abs(want[i])); }
    expect(maxd / maxv).toBeLessThan(1e-4);
    expect(r.greedy).toEqual(ref.formats[fmt].greedy);
    expect(r.keep).toBe(ref.prompt_ids.length - 1);
    expect(r.reuseDiff / maxv).toBeLessThan(1e-5);
    expect(r.stepDiff / maxv).toBeLessThan(1e-5);
  });
}

test('the worker uses WebGPU, falls back to WebAssembly when the device is lost, and keeps answering', async ({ page }) => {
  await serveFixtures(page);
  await page.goto('./');
  const code = await bundle(resolve(here, '../src/engine/worker.ts'));
  const base = new URL('__fx/', page.url()).href;
  const turns = ref.turns.map(([role, text]: [string, string]) => ({ role, text }));
  const events = await page.evaluate(async ([src, b, t]) => {
    const w = new Worker(URL.createObjectURL(new Blob([src as string], { type: 'text/javascript' })), { type: 'module' });
    const log: any[] = [];
    const waitFor = (pred: (e: any) => boolean) => new Promise<any>((res) => {
      const f = (m: MessageEvent) => { log.push(m.data); if (pred(m.data)) { w.removeEventListener('message', f); res(m.data); } };
      w.addEventListener('message', f);
    });
    const params = { temperature: 0, topK: 1, maxNewChars: 40, seed: 1, stopAtNewline: false };
    let r = waitFor((e) => e.type === 'ready' || e.type === 'error');
    w.postMessage({ type: 'load', modelId: 'boop2-tiny', manifestUrl: `${b}boop2-tiny.int4.manifest.json`, backend: 'webgpu' });
    const first = await r;
    r = waitFor((e) => (e.type === 'done' || e.type === 'error') && e.id === 'a');
    w.postMessage({ type: 'generate', id: 'a', prompt: '', params, turns: t });
    await r;
    const textA = log.filter((e) => e.type === 'token' && e.id === 'a').map((e) => e.text).join('');
    r = waitFor((e) => e.type === 'ready' || (e.type === 'error' && !e.id));
    w.postMessage({ type: 'simulate-gpu-loss' });
    const second = await r;
    r = waitFor((e) => (e.type === 'done' || e.type === 'error') && e.id === 'b');
    w.postMessage({ type: 'generate', id: 'b', prompt: '', params, turns: t });
    await r;
    const textB = log.filter((e) => e.type === 'token' && e.id === 'b').map((e) => e.text).join('');
    w.terminate();
    return { first, second, textA, textB, types: log.map((e) => e.type + (e.id ? `:${e.id}` : '')) };
  }, [code, base, turns] as const);
  // the fixture manifest names its model 'boop2-tiny'
  expect(events.first.type).toBe('ready');
  expect(events.first.backend).toBe('webgpu');
  expect(events.types).toContain('reloading');
  expect(events.second.type).toBe('ready');
  expect(events.second.backend).toBe('wasm-simd');
  expect(events.types).toContain('done:a');
  expect(events.types).toContain('done:b');
  // greedy decoding on either engine gives the same reply on this fixture
  expect(events.textA.length).toBeGreaterThan(0);
  expect(events.textB).toBe(events.textA);
});
