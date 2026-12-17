// Boop 2 (browser format 4) loading in the real app, with the tiny random-weight fixture served in
// place of a model: verified shard download, offline reload and reply, corrupt and missing files,
// an interrupted download that resumes, and a browser storage quota too small to keep the model.
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type BrowserContext, type Page } from '@playwright/test';

const here = dirname(fileURLToPath(import.meta.url));
const fixtures = resolve(here, '../tests/fixtures/boop2-tiny');
const ID = 'boop2-tiny';

interface Opts { fmt?: string; tamper?: (name: string, body: Buffer, n: number) => Buffer | 'abort' | 404 | null }

/** Serve a registry whose default model is the fixture, and the fixture's files. Returns request counts. */
async function serve(context: BrowserContext, opts: Opts = {}) {
  const fmt = opts.fmt ?? 'int4';
  const counts = new Map<string, number>();
  await context.route('**/models/registry.json', async (route) => {
    const res = await route.fetch();
    const reg = await res.json();
    const man = JSON.parse(readFileSync(resolve(fixtures, `boop2-tiny.${fmt}.manifest.json`), 'utf8'));
    for (const m of reg.models) m.default = false;
    reg.models.unshift({
      id: ID, name: 'Boop test', generation: 2, version: '0.0.0', parameters: man.parameters, summary: 'Test fixture',
      default: true, manifest: `models/${ID}/boop2-tiny.${fmt}.manifest.json`, weightsBytes: man.total_bytes,
      samplingDefaults: { temperature: 0, top_k: 1, max_new_chars: 40, memory_turns: 4 }, limitations: [],
      links: reg.models[0].links,
    });
    await route.fulfill({ response: res, json: reg });
  });
  await context.route(`**/models/${ID}/**`, async (route) => {
    const name = new URL(route.request().url()).pathname.split(`/models/${ID}/`)[1];
    const n = (counts.get(name) ?? 0) + 1;
    counts.set(name, n);
    let body: Buffer = readFileSync(resolve(fixtures, name));
    const t = opts.tamper?.(name, body, n);
    if (t === 'abort') return route.abort('connectionreset');
    if (t === 404) return route.fulfill({ status: 404, body: 'missing' });
    if (t) body = t;
    await route.fulfill({ body, contentType: name.endsWith('.json') ? 'application/json' : 'application/octet-stream' });
  });
  return counts;
}

async function ask(page: Page, text: string) {
  await page.locator('#input').fill(text);
  await page.locator('#send-btn').click();
  const last = page.locator('.msg--boop').last();
  await expect(last).not.toHaveClass(/is-streaming/, { timeout: 60_000 });
  return (await last.locator('.msg__text').getAttribute('data-src')) ?? '';
}

const readyState = (page: Page) => expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });

test('loads a format 4 model, answers, then reloads and answers offline', async ({ page, context }) => {
  const counts = await serve(context);
  await page.goto('./');
  await readyState(page);
  await expect(page.locator('#model-select')).toHaveValue(ID);
  const a = await ask(page, 'Hello there');
  expect(a.length).toBeGreaterThan(0);
  expect(counts.get('boop2-tiny.int4.000.bin')).toBe(1);
  await page.locator('#info-btn').click();
  await expect(page.locator('#info-dialog')).toContainText('saved for offline use');
  await page.locator('#info-close').click();
  // wait until the service worker controls the page, so the app shell is cached
  await page.waitForFunction(() => navigator.serviceWorker?.controller != null, null, { timeout: 30_000 }).catch(() => page.reload());
  await page.waitForFunction(() => navigator.serviceWorker?.controller != null, null, { timeout: 30_000 });
  await page.reload();
  await readyState(page);
  await page.evaluate(() => localStorage.removeItem('boop.conversations.v1')); // start from a fresh chat
  await context.setOffline(true);
  await page.reload();
  await readyState(page);
  const b = await ask(page, 'Hello there');
  expect(b).toBe(a); // greedy, same prompt, same model
  expect(counts.get('boop2-tiny.int4.000.bin')).toBe(1); // weights came from the verified cache
  await context.setOffline(false);
});

test('a corrupt shard is fetched again once, then reported', async ({ page, context }) => {
  const counts = await serve(context, {
    tamper: (name, body) => (name.endsWith('.bin') ? Buffer.concat([body.subarray(0, 100), Buffer.from([body[100] ^ 1]), body.subarray(101)]) : null),
  });
  await page.goto('./');
  await expect(page.locator('#model-error')).toBeVisible({ timeout: 60_000 });
  await expect(page.locator('#model-error')).toContainText('integrity check');
  expect(counts.get('boop2-tiny.int4.000.bin')).toBe(2);
  await expect(page.locator('#send-btn')).toBeDisabled();
});

test('a missing shard is reported clearly', async ({ page, context }) => {
  await serve(context, { tamper: (name) => (name.endsWith('.bin') ? 404 : null) });
  await page.goto('./');
  await expect(page.locator('#model-error')).toBeVisible({ timeout: 60_000 });
  await expect(page.locator('#model-error')).toContainText('HTTP 404');
});

test('an interrupted download can be retried and keeps the shards it already verified', async ({ page, context }) => {
  // the f32 fixture has two shards: the second fails on its first request
  const counts = await serve(context, { fmt: 'f32', tamper: (name, _b, n) => (name.endsWith('.001.bin') && n === 1 ? 'abort' : null) });
  await page.goto('./');
  await expect(page.locator('#model-error')).toBeVisible({ timeout: 60_000 });
  await page.locator('#retry-load').click();
  await readyState(page);
  expect(counts.get('boop2-tiny.f32.000.bin')).toBe(1); // reused from the cache
  expect(counts.get('boop2-tiny.f32.001.bin')).toBe(2);
  expect((await ask(page, 'Hi')).length).toBeGreaterThan(0);
});

test('with too little storage the model still runs, and is not marked as saved', async ({ page, context, browserName }) => {
  test.skip(browserName !== 'chromium', 'uses a Chromium DevTools quota override');
  await serve(context);
  await page.goto('./');
  const cdp = await context.newCDPSession(page);
  await cdp.send('Storage.clearDataForOrigin', { origin: new URL(page.url()).origin, storageTypes: 'cache_storage' });
  await cdp.send('Storage.overrideQuotaForOrigin', { origin: new URL(page.url()).origin, quotaSize: 4096 });
  await page.evaluate(() => localStorage.removeItem('boop.downloaded'));
  await page.reload();
  await readyState(page);
  expect((await ask(page, 'Hi')).length).toBeGreaterThan(0);
  await page.locator('#info-btn').click();
  await expect(page.locator('#info-dialog')).not.toContainText('saved for offline use');
});
