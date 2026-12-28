// Takes the README's screenshots of the built app (desktop light and mobile dark) with real replies from the
// default model. It downloads and runs that model, so for Boop 2 run it on free compute such as Colab.
//
//   npm run build && npm run screenshots -- --out ../docs/assets/screenshots
//
// It serves dist/ with `vite preview` and fails if the page logs an error. Replies are sampled
// by the model as usual, so they differ from run to run.
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { chromium, devices } from '@playwright/test';
import { preview } from 'vite';

const arg = (name, fallback) => {
  const i = process.argv.indexOf(name);
  return i > -1 ? process.argv[i + 1] : fallback;
};
const outDir = resolve(arg('--out', 'screenshots'));
const scale = Number(arg('--scale', '2'));
mkdirSync(outDir, { recursive: true });

const server = await preview({ preview: { port: 0 }, logLevel: 'error' });
const url = server.resolvedUrls.local[0];
const browser = await chromium.launch(process.env.PLAYWRIGHT_CHROMIUM_PATH ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH } : {});
const layouts = [
  ['desktop', 'light', { viewport: { width: 1280, height: 800 }, deviceScaleFactor: scale }],
  ['mobile', 'dark', { ...devices['Pixel 7'] }],
];
let failed = false;

async function send(page, text) {
  await page.fill('#input', text);
  await page.keyboard.press('Enter');
  await page.waitForSelector('#stop-btn', { state: 'hidden', timeout: 180_000 });
}

try {
  for (const [name, theme, options] of layouts) {
    const context = await browser.newContext({ ...options, colorScheme: theme });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text());
    });
    await page.goto(url);
    // A large model asks before it downloads.
    const confirm = page.locator('#confirm-dialog[open] #confirm-ok');
    await confirm.waitFor({ timeout: 15_000 }).then(
      () => confirm.click(),
      () => {},
    );
    await page.waitForSelector('#app[data-model-state="ready"]', { timeout: 300_000 });
    for (const text of ['Who made you?', 'My name is Priya.', "What's my name?"]) await send(page, text);
    await page.screenshot({ path: `${outDir}/${name}-${theme}.png` });
    console.log(`${name} ${theme}: ${errors.length ? errors.join('; ') : 'no errors'}`);
    console.log((await page.locator('.msg__text').allTextContents()).join(' | '));
    if (errors.length) failed = true;
    await context.close();
  }
} finally {
  await browser.close();
  await new Promise((r) => server.httpServer.close(r));
}
if (failed) process.exit(1);
