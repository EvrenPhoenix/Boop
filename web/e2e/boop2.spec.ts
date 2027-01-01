// The released Boop 2 in the real app: first visit, download, chat, then a reload from the browser's cache.
// It downloads 101 MB and runs the model, so it only runs when asked (never in CI):
//   npm run build && BOOP_E2E_REAL=1 npx playwright test boop2 --project=desktop
// With BOOP_E2E_URL set it tests the deployed site instead.
import { expect, test, type Page } from '@playwright/test';

test.skip(!process.env.BOOP_E2E_REAL, 'set BOOP_E2E_REAL=1 to run the released Boop 2');
test.setTimeout(600_000);

async function ask(page: Page, text: string) {
  await page.locator('#input').fill(text);
  await page.locator('#send-btn').click();
  const last = page.locator('.msg--boop').last();
  await expect(last).not.toHaveClass(/is-streaming/, { timeout: 180_000 });
  return (await last.locator('.msg__text').getAttribute('data-src')) ?? '';
}

const ready = (page: Page) => expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 300_000 });

test('Boop 2 downloads once, chats, and loads again from the cache', async ({ page }) => {
  const problems: string[] = [];
  page.on('console', (m) => { if (m.type() === 'error') problems.push(`console: ${m.text()}`); });
  page.on('pageerror', (e) => problems.push(`page error: ${e.message}`));
  page.on('response', (r) => { if (r.status() >= 400) problems.push(`HTTP ${r.status()}: ${r.url()}`); });
  const outside: string[] = [];

  await page.goto('./');
  const origin = new URL(page.url()).origin;
  page.on('request', (r) => { if (!r.url().startsWith(origin) && !r.url().startsWith('data:')) outside.push(r.url()); });
  await expect(page.locator('#confirm-dialog')).toContainText('Download Boop 2.1?');
  await page.evaluate(() => localStorage.setItem('boop.settings.v1',
    JSON.stringify({ temperature: 0, topK: 15, maxNewChars: 200, memoryTurns: 6 })));
  await page.reload();
  await page.locator('#confirm-ok').click();
  await ready(page);
  await expect(page.locator('#model-select')).toHaveValue('boop-2.1');

  const who = await ask(page, 'Who are you?');
  console.log('reply:', who);
  expect(who).toContain('Boop');
  console.log('reply:', await ask(page, "Hi! I'm Priya."));
  const name = await ask(page, "What's my name?");
  console.log('reply:', name);
  expect(name).toContain('Priya');

  await page.locator('#info-btn').click();
  await expect(page.locator('#info-dialog')).toContainText('100,682,496');
  console.log('info:', (await page.locator('#info-dialog').innerText()).match(/Loaded[^\n]*/)?.[0]);
  await page.locator('#info-close').click();

  await page.reload();
  await ready(page); // no download question the second time
  await expect(page.locator('#model-select')).toHaveValue('boop-2.1');
  await page.locator('#info-btn').click();
  await expect(page.locator('#info-dialog')).toContainText("from this browser's cache");
  expect(problems).toEqual([]);
  expect(outside).toEqual([]);
});
