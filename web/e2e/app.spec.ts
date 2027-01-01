import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test, type Page } from '@playwright/test';

const fixtureDir = resolve(dirname(fileURLToPath(import.meta.url)), '../tests/fixtures');
const fixtureFor = (id: string) => JSON.parse(readFileSync(resolve(fixtureDir, `${id}-parity.json`), 'utf8'));
const registry = JSON.parse(readFileSync(resolve(dirname(fileURLToPath(import.meta.url)), '../../models/registry.json'), 'utf8'));
const defaultModel: { id: string; name: string; parameters: number } = registry.models.find((m: { default?: boolean }) => m.default);
// The model these tests chat with. Boop 2, the default, is too big to run in CI (and model inference does not run
// there), so visitors in these tests arrive having chosen Boop-1.7. Boop 2's loading path is covered by v4.spec.ts.
const chatModel: typeof defaultModel = registry.models.find((m: { id: string }) => m.id === 'boop-1.7');
const tooBigForCi = new Set(['boop-2', 'boop-2.1']);

/** Collect console errors and failed requests so every test can assert there were none. */
function watch(page: Page) {
  const problems: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') problems.push(`console: ${m.text()}`);
  });
  page.on('pageerror', (e) => problems.push(`page error: ${e.message}`));
  page.on('requestfailed', (r) => problems.push(`request failed: ${r.url()} (${r.failure()?.errorText})`));
  page.on('response', (r) => {
    if (r.status() >= 400) problems.push(`HTTP ${r.status()}: ${r.url()}`);
  });
  return problems;
}

async function ready(page: Page) {
  await page.goto('./');
  await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
}

/** On narrow screens the chat list and Settings are in a drawer: open it if it is closed. */
async function openSidebar(page: Page) {
  // Judged by the app's state, not by visibility: a closing drawer stays visible until its transition ends.
  const narrow = (page.viewportSize()?.width ?? 1280) < 900;
  if (narrow && !(await page.locator('#app').getAttribute('class'))?.includes('sidebar-open')) await page.locator('#menu-btn').click();
  await expect(page.locator('#sidebar')).toBeVisible();
}

async function lastReply(page: Page) {
  const last = page.locator('.msg--boop').last();
  await expect(last).not.toHaveClass(/is-streaming/, { timeout: 60_000 });
  return last;
}

const chooseChatModel = (id: string) => {
  if (!localStorage.getItem('boop.model')) localStorage.setItem('boop.model', JSON.stringify(id));
};
test.beforeEach(async ({ page }, info) => {
  if (!info.title.startsWith('a first visit')) await page.addInitScript(chooseChatModel, chatModel.id);
});

test('a first visit offers Boop 2 and starts with a small Boop if the download is declined', async ({ page }) => {
  const problems = watch(page);
  const big: string[] = [];
  page.on('request', (r) => {
    if (/models\/boop-2(\.1)?\/.*\.bin/.test(r.url())) big.push(r.url());
  });
  await page.goto('./');
  await expect(page.locator('#confirm-dialog')).toContainText(`Download ${defaultModel.name}?`);
  await page.locator('#confirm-dialog button[value="cancel"]').click();
  await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
  await expect(page.locator('#model-select')).toHaveValue(chatModel.id);
  expect(big).toEqual([]);
  expect(problems).toEqual([]);
});

test('loads a model and answers from it, with no errors or failed requests', async ({ page }) => {
  const problems = watch(page);
  const external: string[] = [];
  page.on('request', (r) => {
    if (!r.url().startsWith(new URL(page.url() || 'http://x').origin) && !r.url().startsWith('data:')) external.push(r.url());
  });
  await ready(page);
  await expect(page.locator('#model-select')).toHaveValue(chatModel.id);
  for (const m of registry.models) await expect(page.locator('#model-select')).toContainText(m.name);
  await page.locator('#input').fill('who made you?');
  await page.locator('#send-btn').click();
  await expect(page.locator('.msg--user').last()).toHaveText('who made you?');
  const reply = await lastReply(page);
  const text = (await reply.locator('.msg__text').textContent())?.trim() ?? '';
  expect(text.length).toBeGreaterThan(0);
  await expect(reply.locator('.msg__meta')).toContainText(chatModel.name);
  await expect(reply.locator('.msg__meta')).toHaveAttribute('title', /characters/);
  // stored only locally
  const saved = await page.evaluate(() => localStorage.getItem('boop.conversations.v1'));
  expect(saved).toContain('who made you?');
  expect(problems).toEqual([]);
  expect(external.filter((u) => !u.startsWith(new URL(page.url()).origin))).toEqual([]);
});

test('stop, regenerate, copy, new chat and delete', async ({ page, context, browserName }) => {
  const problems = watch(page);
  await ready(page);
  // a long, free-wheeling generation that we stop part-way
  await page.evaluate(() => {
    const s = { temperature: 1.5, topK: 96, maxNewChars: 600, memoryTurns: 3 };
    localStorage.setItem('boop.settings.v1', JSON.stringify(s));
  });
  await page.reload();
  await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
  await page.locator('#input').fill('tell me a story');
  await page.locator('#input').press('Enter');
  await expect(page.locator('#stop-btn')).toBeVisible();
  await page.locator('#stop-btn').click();
  const stopped = await lastReply(page);
  await expect(page.locator('#send-btn')).toBeVisible();
  await expect(stopped.locator('.msg__note, .msg__actions')).not.toHaveCount(0);

  // regenerate replaces the last reply
  await page.locator('.msg--boop').last().getByRole('button', { name: 'Regenerate' }).click();
  await lastReply(page);
  await expect(page.locator('.msg--boop')).toHaveCount(1);

  // copy (clipboard permission only exists in Chromium)
  if (browserName === 'chromium') await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  const copyBtn = page.locator('.msg--boop').last().getByRole('button', { name: 'Copy' });
  if (await copyBtn.count()) {
    await copyBtn.click();
    await expect(page.locator('#toast')).toHaveText(/Copied|Couldn't copy/);
  }

  // new chat shows the welcome screen; the old chat stays in the list
  await openSidebar(page);
  await page.locator('#new-chat').click();
  await expect(page.locator('#welcome')).toBeVisible();
  await openSidebar(page);
  await expect(page.locator('.chat-item')).toHaveCount(1);

  // delete all chats, from Settings
  await page.locator('#settings-btn').click();
  await page.locator('#clear-history').click();
  await page.locator('#confirm-ok').click();
  await expect(page.locator('.chat-item')).toHaveCount(0);
  expect(await page.evaluate(() => localStorage.getItem('boop.conversations.v1'))).toBeNull();
  expect(problems).toEqual([]);
});

test('settings, model information and theme', async ({ page }) => {
  await ready(page);
  await openSidebar(page);
  await page.locator('#settings-btn').click();
  await expect(page.locator('#settings-dialog')).toBeVisible();
  await page.locator('#temperature').fill('0.3');
  await expect(page.locator('#temperature-out')).toHaveText('0.30');
  await page.getByRole('button', { name: 'Done' }).click();
  // on a phone the drawer closed when Settings opened, so the chat page is usable straight away
  await expect(page.locator('#app')).not.toHaveClass(/sidebar-open/);
  expect(await page.evaluate(() => JSON.parse(localStorage.getItem('boop.settings.v1') ?? '{}').temperature)).toBe(0.3);

  await page.locator('#info-btn').click();
  const info = page.locator('#info-dialog');
  await expect(info).toContainText(chatModel.parameters.toLocaleString('en-GB'));
  await expect(info).toContainText('Evren Phoenix');
  await expect(info).toContainText('runs entirely on your device');
  await page.locator('#info-close').click();

  // the theme follows the device until you choose one, and the choice is remembered
  await openSidebar(page);
  await page.locator('#settings-btn').click();
  await page.locator('#settings-dialog').getByRole('radio', { name: 'Dark' }).check();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.getByRole('button', { name: 'Done' }).click();
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
});

test('a chat can be renamed, exported and deleted from its menu', async ({ page }) => {
  const problems = watch(page);
  await ready(page);
  await page.locator('#input').fill('who made you?');
  await page.locator('#send-btn').click();
  await lastReply(page);

  await openSidebar(page);
  await page.getByRole('button', { name: 'Options for chat: who made you?' }).click();
  await page.getByRole('menuitem', { name: 'Rename' }).click();
  await page.locator('.chat-item__rename').fill('About Boop');
  await page.locator('.chat-item__rename').press('Enter');
  await expect(page.locator('.chat-item__open')).toHaveText('About Boop');

  await page.getByRole('button', { name: 'Options for chat: About Boop' }).click();
  const download = page.waitForEvent('download');
  await page.getByRole('menuitem', { name: 'Export' }).click();
  expect((await download).suggestedFilename()).toMatch(/\.(json|md|txt)$/);

  await openSidebar(page);
  await page.getByRole('button', { name: 'Options for chat: About Boop' }).click();
  await page.getByRole('menuitem', { name: 'Delete' }).click();
  await page.locator('#confirm-ok').click();
  await expect(page.locator('.chat-item')).toHaveCount(0);
  await expect(page.locator('#welcome')).toBeVisible();
  expect(problems).toEqual([]);
});

test('greedy generation in the browser matches the PyTorch reference', async ({ page }) => {
  const problems = watch(page);
  await ready(page);
  // temperature 0 is deterministic: the browser must produce exactly the reference text
  // (data-src holds the model's raw text; the visible text is that text rendered as Markdown)
  await page.evaluate(() => localStorage.setItem('boop.settings.v1', JSON.stringify({ temperature: 0, topK: 15, maxNewChars: 200, memoryTurns: 0 })));
  await page.reload();
  await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
  await page.locator('#input').fill('who made you?');
  await page.locator('#send-btn').click();
  const reply = await lastReply(page);
  // the PyTorch reference for this prompt ("creator" case, greedy), trimmed as the app does
  const expected = (id: string) => fixtureFor(id).cases.find((c: { name: string }) => c.name === 'creator').greedy.trim();
  await expect(reply.locator('.msg__text')).toHaveAttribute('data-src', expected(chatModel.id));

  // every other model in the selector also reproduces its own reference, and the choice is remembered
  for (const m of registry.models.filter((x: { id: string }) => x.id !== chatModel.id && !tooBigForCi.has(x.id))) {
    await page.locator('#model-select').selectOption(m.id);
    // larger downloads ask first (unless already stored in this browser)
    const ok = page.locator('#confirm-ok');
    if (await ok.isVisible({ timeout: 2000 }).catch(() => false)) await ok.click();
    await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
    await page.locator('#input').fill('who made you?');
    await page.locator('#send-btn').click();
    const r = await lastReply(page);
    await expect(r.locator('.msg__text')).toHaveAttribute('data-src', expected(m.id));
    await page.reload();
    await expect(page.locator('#model-select')).toHaveValue(m.id);
    await expect(page.locator('#app')).toHaveAttribute('data-model-state', 'ready', { timeout: 60_000 });
    // On reload the app starts at the welcome screen. Reopen the saved conversation.
    await openSidebar(page);
    await page.locator('.chat-item__open').first().click();
    await expect(page.locator('.msg--boop').last().locator('.msg__text')).toHaveAttribute('data-src', expected(m.id));
    await page.locator('#info-btn').click();
    await expect(page.locator('#info-dialog')).toContainText(m.parameters.toLocaleString('en-GB'));
    await page.locator('#info-close').click();
  }
  expect(problems).toEqual([]);
});
