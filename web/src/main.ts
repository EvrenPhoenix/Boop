import '@fontsource-variable/fredoka';
import '@fontsource-variable/nunito';
import './styles.css';

import { createEngineClient, type EngineClient } from './engine/client';
import { randomSeed } from './engine/sampler';
import type { HostEvent } from './engine/types';
import { chatPrompt, cleanUserText, type Exchange } from './prompt';
import { newId, store, type Conversation, type Message, type Settings } from './storage';
import { icons } from './ui/icons';
import { mascotSvg } from './ui/mascot';
import { renderMarkdown } from './ui/markdown';

interface ModelEntry {
  id: string;
  name: string;
  generation: number;
  version: string;
  parameters: number;
  summary: string;
  default: boolean;
  manifest: string;
  weightsBytes: number;
  /** Browser format version; 4 = Boop 2 (chat turns, sharded download). */
  format?: number;
  candidate?: boolean;
  samplingDefaults: { temperature: number; top_k: number; max_new_chars: number; memory_turns: number };
  limitations: string[];
  links: { modelCard: string; release: string };
}

const BASE = import.meta.env.BASE_URL;
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const nf = new Intl.NumberFormat('en-GB');

const el = {
  app: $('app'),
  sidebar: $('sidebar'),
  scrim: $('scrim'),
  menuBtn: $<HTMLButtonElement>('menu-btn'),
  chatList: $<HTMLUListElement>('chat-list'),
  chatListEmpty: $('chat-list-empty'),
  modelSelect: $<HTMLSelectElement>('model-select'),
  statusDot: $('status-dot'),
  loader: $('loader'),
  loaderLabel: $('loader-label'),
  loaderPct: $('loader-pct'),
  loaderBar: $('loader-bar'),
  loaderCancel: $<HTMLButtonElement>('loader-cancel'),
  modelError: $('model-error'),
  modelErrorText: $('model-error-text'),
  conversation: $('conversation'),
  welcome: $('welcome'),
  welcomeName: $('welcome-name'),
  welcomeMascot: $<HTMLButtonElement>('welcome-mascot'),
  messages: $<HTMLOListElement>('messages'),
  composer: $<HTMLFormElement>('composer'),
  input: $<HTMLTextAreaElement>('input'),
  sendBtn: $<HTMLButtonElement>('send-btn'),
  stopBtn: $<HTMLButtonElement>('stop-btn'),
  themeBtn: $<HTMLButtonElement>('theme-btn'),
  settingsDialog: $<HTMLDialogElement>('settings-dialog'),
  infoDialog: $<HTMLDialogElement>('info-dialog'),
  infoBody: $('info-body'),
  confirmDialog: $<HTMLDialogElement>('confirm-dialog'),
  toast: $('toast'),
  announcer: $('announcer'),
};

const state = {
  models: [] as ModelEntry[],
  modelId: '',
  modelState: 'loading' as 'loading' | 'ready' | 'error',
  loadInfo: null as null | { fromCache: boolean; loadMs: number; backend?: string },
  conversations: [] as Conversation[],
  currentId: null as string | null,
  generating: null as null | { convId: string; msgId: string },
  settings: { temperature: 0.7, topK: 15, maxNewChars: 300, memoryTurns: 3 } as Settings,
};

let engine: EngineClient;

/* ---------- helpers ---------- */

function fillIcons(root: ParentNode = document): void {
  root.querySelectorAll<HTMLElement>('[data-icon]').forEach((n) => {
    const name = n.dataset.icon as keyof typeof icons;
    if (icons[name]) n.insertAdjacentHTML('afterbegin', icons[name]);
    n.removeAttribute('data-icon');
  });
  root.querySelectorAll<HTMLElement>('[data-mascot]').forEach((n) => {
    n.innerHTML = mascotSvg({ size: Number(n.dataset.mascot) });
    n.removeAttribute('data-mascot');
  });
}

let toastTimer = 0;
function toast(text: string): void {
  el.toast.textContent = text;
  el.toast.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => el.toast.classList.remove('is-visible'), 2200);
}

function announce(text: string): void {
  el.announcer.textContent = '';
  window.setTimeout(() => (el.announcer.textContent = text), 50);
}

function currentModel(): ModelEntry | undefined {
  return state.models.find((m) => m.id === state.modelId);
}

function currentConversation(): Conversation | undefined {
  return state.conversations.find((c) => c.id === state.currentId);
}

function save(): void {
  if (!store.saveConversations(state.conversations)) toast("Couldn't save: this browser's storage is full or turned off.");
}

async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  }
}

function confirmAction(title: string, text: string, okLabel = 'Delete'): Promise<boolean> {
  return new Promise((resolve) => {
    $('confirm-title').textContent = title;
    $('confirm-text').textContent = text;
    $('confirm-ok').textContent = okLabel;
    el.confirmDialog.returnValue = '';
    el.confirmDialog.addEventListener('close', () => resolve(el.confirmDialog.returnValue === 'ok'), { once: true });
    el.confirmDialog.showModal();
  });
}

/* ---------- theme ---------- */

function applyTheme(t: 'light' | 'dark'): void {
  document.documentElement.dataset.theme = t;
  el.themeBtn.innerHTML = t === 'dark' ? icons.sun : icons.moon;
  el.themeBtn.setAttribute('aria-label', t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
}

/* ---------- sidebar ---------- */

function setSidebar(open: boolean): void {
  el.app.classList.toggle('sidebar-open', open);
  el.scrim.hidden = !open;
  el.menuBtn.setAttribute('aria-expanded', String(open));
  if (open) (el.sidebar.querySelector('#new-chat') as HTMLElement)?.focus();
}

function renderChatList(): void {
  const sorted = [...state.conversations].sort((a, b) => b.updatedAt - a.updatedAt);
  el.chatList.innerHTML = '';
  el.chatListEmpty.hidden = sorted.length > 0;
  for (const c of sorted) {
    const li = document.createElement('li');
    li.className = 'chat-item' + (c.id === state.currentId ? ' is-active' : '');
    const open = document.createElement('button');
    open.type = 'button';
    open.className = 'chat-item__open';
    open.innerHTML = icons.chat;
    const title = document.createElement('span');
    title.textContent = c.title;
    open.append(title);
    if (c.id === state.currentId) open.setAttribute('aria-current', 'true');
    open.addEventListener('click', () => {
      openConversation(c.id);
      if (window.matchMedia('(max-width: 899px)').matches) setSidebar(false);
    });
    const del = document.createElement('button');
    del.type = 'button';
    del.className = 'icon-btn chat-item__delete';
    del.setAttribute('aria-label', `Delete chat: ${c.title}`);
    del.innerHTML = icons.trash;
    del.addEventListener('click', async () => {
      if (await confirmAction('Delete this chat?', `"${c.title}" will be removed from this browser.`)) deleteConversation(c.id);
    });
    const ren = document.createElement('button');
    ren.type = 'button';
    ren.className = 'icon-btn chat-item__delete';
    ren.setAttribute('aria-label', `Rename chat: ${c.title}`);
    ren.innerHTML = icons.pencil;
    ren.addEventListener('click', () => renameConversation(c.id, li));
    const exp = document.createElement('button');
    exp.type = 'button';
    exp.className = 'icon-btn chat-item__delete';
    exp.setAttribute('aria-label', `Export chat: ${c.title}`);
    exp.innerHTML = icons.download;
    exp.addEventListener('click', () => exportConversation(c));
    li.append(open, ren, exp, del);
    el.chatList.append(li);
  }
}

function renameConversation(id: string, li: HTMLLIElement): void {
  const c = state.conversations.find((x) => x.id === id);
  if (!c) return;
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'chat-item__rename';
  input.value = c.title;
  input.maxLength = 80;
  input.setAttribute('aria-label', 'New chat name');
  li.replaceChildren(input);
  input.focus();
  input.select();
  let done = false;
  const finish = (keep: boolean) => {
    if (done) return;
    done = true;
    const t = input.value.trim();
    if (keep && t) {
      c.title = t;
      save();
      announce(`Chat renamed to ${t}`);
    }
    renderChatList();
  };
  input.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') finish(true);
    if (ev.key === 'Escape') finish(false);
  });
  input.addEventListener('blur', () => finish(true));
}

/** Save a chat as a Markdown file on this device (no network involved). */
function exportConversation(c: Conversation): void {
  const lines = [`# ${c.title}`, '', `Exported from Boop on ${new Date().toLocaleString('en-GB')}.`, ''];
  for (const m of c.messages) {
    const who = m.role === 'user' ? 'You' : (state.models.find((x) => x.id === m.meta?.modelId)?.name ?? 'Boop');
    lines.push(`**${who}:** ${m.text}`, '');
  }
  const blob = new Blob([lines.join('\n')], { type: 'text/markdown' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${c.title.replace(/[^\w -]+/g, '').trim().slice(0, 40) || 'boop-chat'}.md`;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  toast('Chat exported');
}

/* ---------- messages ---------- */

function messageEl(conv: Conversation, m: Message): HTMLLIElement {
  const li = document.createElement('li');
  li.className = `msg msg--${m.role}`;
  li.dataset.id = m.id;
  if (m.role === 'user') {
    const b = document.createElement('div');
    b.className = 'msg__bubble';
    b.textContent = m.text;
    li.append(b);
    return li;
  }
  const avatar = document.createElement('div');
  avatar.className = 'msg__avatar';
  avatar.innerHTML = mascotSvg({ size: 34, label: 'Boop' });
  const body = document.createElement('div');
  body.className = 'msg__body';
  const name = document.createElement('div');
  name.className = 'msg__name';
  const model = state.models.find((x) => x.id === m.meta?.modelId);
  name.textContent = model?.name ?? 'Boop';
  const bubble = document.createElement('div');
  bubble.className = 'msg__bubble';
  const text = document.createElement('div');
  text.className = 'msg__text';
  renderMarkdown(m.text, text);
  bubble.append(text);
  body.append(name, bubble);
  li.append(avatar, body);
  updateBoopMessage(li, conv, m);
  return li;
}

function updateBoopMessage(li: HTMLLIElement, conv: Conversation, m: Message): void {
  const streaming = m.status === 'streaming';
  li.classList.toggle('is-streaming', streaming);
  li.classList.toggle('is-error', m.status === 'error');
  const body = li.querySelector('.msg__body')!;
  body.querySelector('.msg__note')?.remove();
  body.querySelector('.msg__actions')?.remove();
  const textEl = li.querySelector<HTMLElement>('.msg__text')!;
  if (textEl.dataset.src !== m.text) {
    renderMarkdown(m.text, textEl);
    textEl.dataset.src = m.text;
  }
  li.querySelector('.msg__bubble')!.classList.toggle('is-empty', !m.text && !streaming);

  let note = '';
  if (m.status === 'error') note = m.error ?? 'Something went wrong.';
  else if (m.status === 'stopped') note = m.text ? 'Stopped.' : 'Stopped before Boop said anything.';
  else if (m.status === 'done' && !m.text) note = "Boop didn't say anything this time. Try regenerating.";
  if (note) {
    const n = document.createElement('p');
    n.className = 'msg__note';
    n.textContent = note;
    body.append(n);
  }
  if (streaming) return;
  const actions = document.createElement('div');
  actions.className = 'msg__actions';
  if (m.text) {
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.className = 'action-btn';
    copy.innerHTML = `${icons.copy}<span>Copy</span>`;
    copy.addEventListener('click', async () => {
      const ok = await copyText(m.text);
      toast(ok ? 'Copied' : "Couldn't copy");
      if (ok) {
        copy.innerHTML = `${icons.check}<span>Copied</span>`;
        window.setTimeout(() => (copy.innerHTML = `${icons.copy}<span>Copy</span>`), 1600);
      }
    });
    actions.append(copy);
  }
  const isLast = conv.messages[conv.messages.length - 1]?.id === m.id;
  if (isLast) {
    const regen = document.createElement('button');
    regen.type = 'button';
    regen.className = 'action-btn';
    regen.innerHTML = `${icons.regenerate}<span>Regenerate</span>`;
    regen.disabled = state.modelState !== 'ready' || state.generating !== null;
    regen.addEventListener('click', () => regenerate(conv.id, m.id));
    actions.append(regen);
  }
  if (m.meta?.ms !== undefined && m.meta.chars !== undefined) {
    const meta = document.createElement('span');
    meta.className = 'msg__meta';
    const secs = m.meta.ms / 1000;
    meta.textContent = `${m.meta.chars} chars · ${secs < 1 ? secs.toFixed(2) : secs.toFixed(1)} s · temp ${m.meta.temperature}`;
    meta.title = `Generated on this device with seed ${m.meta.seed}, top-k ${m.meta.topK}`;
    actions.append(meta);
  }
  body.append(actions);
}

function renderConversation(): void {
  const conv = currentConversation();
  el.messages.innerHTML = '';
  const empty = !conv || conv.messages.length === 0;
  el.welcome.hidden = !empty;
  el.messages.hidden = empty;
  if (conv) for (const m of conv.messages) el.messages.append(messageEl(conv, m));
  scrollToBottom(true);
}

function isNearBottom(): boolean {
  const c = el.conversation;
  return c.scrollHeight - c.scrollTop - c.clientHeight < 120;
}

function scrollToBottom(force = false): void {
  if (force || isNearBottom()) el.conversation.scrollTop = el.conversation.scrollHeight;
}

/* ---------- conversations ---------- */

function openConversation(id: string | null): void {
  state.currentId = id;
  renderChatList();
  renderConversation();
  updateComposer();
}

function deleteConversation(id: string): void {
  if (state.generating?.convId === id) stopGeneration();
  state.conversations = state.conversations.filter((c) => c.id !== id);
  save();
  if (state.currentId === id) openConversation(null);
  else renderChatList();
  toast('Chat deleted');
}

function newChat(): void {
  if (state.generating) stopGeneration();
  openConversation(null);
  el.input.focus();
}

/* ---------- generation ---------- */

function historyBefore(conv: Conversation, index: number, turns: number): Exchange[] {
  const out: Exchange[] = [];
  for (let i = 0; i < index; i++) {
    const u = conv.messages[i];
    const b = conv.messages[i + 1];
    if (u.role === 'user' && b?.role === 'boop' && b.text && b.status !== 'error') {
      out.push({ user: u.text, boop: b.text.trim() });
      i++;
    }
  }
  return turns > 0 ? out.slice(-turns) : [];
}

function startGeneration(conv: Conversation, userIndex: number): void {
  const userMsg = conv.messages[userIndex];
  const seed = randomSeed();
  const s = state.settings;
  const boopMsg: Message = {
    id: newId(), role: 'boop', text: '', createdAt: Date.now(), status: 'streaming',
    meta: { modelId: state.modelId, seed, temperature: s.temperature, topK: s.topK, maxNewChars: s.maxNewChars },
  };
  conv.messages.push(boopMsg);
  conv.updatedAt = Date.now();
  state.generating = { convId: conv.id, msgId: boopMsg.id };
  const history = historyBefore(conv, userIndex, s.memoryTurns);
  const prompt = chatPrompt(history, userMsg.text);
  const turns = currentModel()?.format === 4
    ? [...history.flatMap((h) => [{ role: 'user' as const, text: h.user }, { role: 'assistant' as const, text: h.boop }]), { role: 'user' as const, text: userMsg.text }]
    : undefined;
  el.messages.append(messageEl(conv, boopMsg));
  el.messages.setAttribute('aria-busy', 'true');
  scrollToBottom(true);
  updateComposer();
  engine.send({
    type: 'generate', id: boopMsg.id, prompt, turns,
    params: { temperature: s.temperature, topK: s.topK, maxNewChars: s.maxNewChars, seed, stopAtNewline: true },
  });
}

function send(raw: string): void {
  const text = cleanUserText(raw);
  if (!text || state.modelState !== 'ready' || state.generating) return;
  let conv = currentConversation();
  if (!conv) {
    conv = { id: newId(), title: text.slice(0, 48), createdAt: Date.now(), updatedAt: Date.now(), messages: [] };
    state.conversations.push(conv);
    state.currentId = conv.id;
    renderChatList();
  }
  conv.messages.push({ id: newId(), role: 'user', text, createdAt: Date.now() });
  el.welcome.hidden = true;
  el.messages.hidden = false;
  el.messages.append(messageEl(conv, conv.messages[conv.messages.length - 1]));
  el.input.value = '';
  autoSize();
  startGeneration(conv, conv.messages.length - 1);
  save();
}

function regenerate(convId: string, msgId: string): void {
  const conv = state.conversations.find((c) => c.id === convId);
  if (!conv || state.generating || state.modelState !== 'ready') return;
  const idx = conv.messages.findIndex((m) => m.id === msgId);
  if (idx < 1 || idx !== conv.messages.length - 1) return;
  conv.messages.splice(idx, 1);
  el.messages.querySelector(`[data-id="${msgId}"]`)?.remove();
  startGeneration(conv, idx - 1);
}

function stopGeneration(): void {
  if (state.generating) engine.send({ type: 'stop', id: state.generating.msgId });
}

function findMessage(msgId: string): { conv: Conversation; msg: Message } | null {
  for (const conv of state.conversations) {
    const msg = conv.messages.find((m) => m.id === msgId);
    if (msg) return { conv, msg };
  }
  return null;
}

const pendingText = new Map<string, string>();
let frameQueued = false;
function flushTokens(): void {
  frameQueued = false;
  const follow = isNearBottom();
  for (const [id, text] of pendingText) {
    const found = findMessage(id);
    if (!found) continue;
    found.msg.text += text;
    const li = el.messages.querySelector<HTMLLIElement>(`[data-id="${id}"]`);
    const t = li?.querySelector<HTMLElement>('.msg__text');
    if (t) {
      renderMarkdown(found.msg.text, t);
      t.dataset.src = found.msg.text;
    }
  }
  pendingText.clear();
  if (follow) scrollToBottom(true);
}

function finishMessage(msgId: string, update: Partial<Message>): void {
  flushTokens();
  const found = findMessage(msgId);
  if (!found) return;
  const { conv, msg } = found;
  Object.assign(msg, update);
  msg.text = msg.text.trim();
  if (state.generating?.msgId === msgId) state.generating = null;
  conv.updatedAt = Date.now();
  save();
  el.messages.removeAttribute('aria-busy');
  if (conv.id === state.currentId) {
    // refresh actions on every Boop message (only the last offers Regenerate)
    el.messages.querySelectorAll<HTMLLIElement>('.msg--boop').forEach((li) => {
      const m = conv.messages.find((x) => x.id === li.dataset.id);
      if (m) updateBoopMessage(li, conv, m);
    });
    scrollToBottom();
  }
  renderChatList();
  updateComposer();
  if (msg.text) announce(`Boop says: ${msg.text}`);
}

const BACKEND_NAMES: Record<string, string> = { webgpu: 'the graphics processor (WebGPU)', 'wasm-simd': 'the processor (WebAssembly SIMD)', js: 'the processor (JavaScript)' };
const BACKEND_SHORT: Record<string, string> = { webgpu: 'WebGPU', 'wasm-simd': 'WebAssembly SIMD', js: 'JavaScript' };
/** ?backend=wasm or ?backend=webgpu overrides the automatic choice (for comparisons and testing). */
const BACKEND_CHOICE = ((b) => (b === 'wasm' || b === 'webgpu' ? b : 'auto'))(new URLSearchParams(location.search).get('backend')) as 'auto' | 'wasm' | 'webgpu';

function onEngineEvent(e: HostEvent): void {
  switch (e.type) {
    case 'progress': {
      if (e.modelId !== state.modelId) return;
      const labels = { manifest: 'Waking Boop up…', weights: 'Downloading Boop…', verifying: 'Checking the model file…', building: 'Almost ready…' };
      const pct = e.phase === 'weights' ? Math.round((e.loaded / e.total) * 100) : e.phase === 'manifest' ? 0 : 100;
      el.loaderLabel.textContent = labels[e.phase];
      if (e.phase === 'weights' && e.total > 5e6) {
        const now = performance.now();
        dl.samples.push([now, e.loaded]);
        while (dl.samples.length > 2 && now - dl.samples[0][0] > 4000) dl.samples.shift();
        const [t0, b0] = dl.samples[0];
        const rate = now - t0 > 500 ? ((e.loaded - b0) / (now - t0)) * 1000 : 0;
        const left = rate > 0 ? Math.ceil((e.total - e.loaded) / rate) : null;
        el.loaderLabel.textContent = `Downloading ${mbs(e.loaded)} of ${mbs(e.total)}` +
          (rate > 0 ? ` · ${mbs(rate)}/s` : '') + (left !== null ? ` · about ${left < 90 ? `${left} s` : `${Math.round(left / 60)} min`} left` : '');
      }
      el.loaderPct.textContent = e.phase === 'weights' ? `${pct}%` : '';
      el.loaderBar.style.width = `${pct}%`;
      break;
    }
    case 'ready':
      if (e.modelId !== state.modelId) return;
      if (e.stored) store.markDownloaded(e.modelId, true);
      el.loaderCancel.hidden = true;
      state.modelState = 'ready';
      state.loadInfo = { fromCache: e.fromCache, loadMs: e.loadMs, backend: e.backend };
      el.app.dataset.backend = e.backend ?? '';
      updateModelState();
      announce(`${currentModel()?.name ?? 'Boop'} is ready.`);
      break;
    case 'reloading':
      if (e.modelId !== state.modelId) return;
      state.modelState = 'loading';
      el.loaderLabel.textContent = 'Switching Boop to the processor…';
      el.loaderPct.textContent = '';
      updateModelState();
      break;
    case 'error':
      if (e.modelId && e.modelId !== state.modelId) return;
      if (e.id) {
        finishMessage(e.id, { status: 'error', error: e.message });
      } else {
        state.modelState = 'error';
        el.modelErrorText.textContent = e.message;
        updateModelState();
      }
      break;
    case 'token':
      pendingText.set(e.id, (pendingText.get(e.id) ?? '') + e.text);
      if (!frameQueued) {
        frameQueued = true;
        requestAnimationFrame(flushTokens);
      }
      break;
    case 'done': {
      const found = findMessage(e.id);
      const meta = found?.msg.meta ? { ...found.msg.meta, ms: Math.round(e.ms), chars: e.chars } : undefined;
      finishMessage(e.id, { status: e.reason === 'stopped' ? 'stopped' : 'done', meta });
      break;
    }
  }
}

/* ---------- model ---------- */

function updateModelState(): void {
  el.app.dataset.modelState = state.modelState;
  el.loader.hidden = state.modelState !== 'loading';
  el.modelError.hidden = state.modelState !== 'error';
  el.statusDot.title = { loading: 'Loading', ready: 'Ready', error: 'Not loaded' }[state.modelState];
  el.welcomeMascot.querySelector('.mascot')?.classList.toggle('is-sleeping', state.modelState !== 'ready');
  updateComposer();
  renderConversation();
}

const dl = { samples: [] as [number, number][], previous: '' };
const mbs = (b: number) => `${(b / 1e6).toFixed(b < 1e7 ? 1 : 0)} MB`;

/** A model small enough to load without asking: what the app uses when a large download is declined or cancelled. */
const smallModel = (): ModelEntry => state.models.find((x) => x.weightsBytes <= 20e6) ?? state.models[0];

async function loadModel(id: string): Promise<void> {
  const m = state.models.find((x) => x.id === id) ?? state.models[0];
  const big = m.weightsBytes > 20e6 && !store.isDownloaded(m.id);
  if (big) {
    const ok = await confirmAction(`Download ${m.name}?`,
      `${m.name} needs a one-off download of ${mbs(m.weightsBytes)} from this site. It is then kept in this browser so it works offline. ` +
      'On mobile data this may use part of your allowance. Smaller Boops are in the model menu if you prefer.', 'Download');
    if (!ok) {
      if (state.modelId && state.modelId !== m.id) { el.modelSelect.value = state.modelId; return; }
      // nothing else is loaded (a first visit): start with a small Boop rather than none
      const small = smallModel();
      if (small.id === m.id) return;
      toast(`${small.name} is ready instead. ${m.name} is in the model menu whenever you like.`);
      return loadModel(small.id);
    }
  }
  dl.previous = state.modelId && state.modelId !== m.id ? state.modelId : dl.previous;
  dl.samples = [];
  el.loaderCancel.hidden = !(m.weightsBytes > 20e6);
  state.modelId = m.id;
  state.settings = { ...modelDefaults(), ...store.loadSettings() };
  state.modelState = 'loading';
  state.loadInfo = null;
  store.saveModel(m.id);
  el.modelSelect.value = m.id;
  el.welcomeName.textContent = m.name;
  el.loaderBar.style.width = '0%';
  el.loaderLabel.textContent = 'Waking Boop up…';
  el.loaderPct.textContent = '';
  updateModelState();
  engine.send({ type: 'load', modelId: m.id, manifestUrl: new URL(BASE + m.manifest, location.href).href, backend: BACKEND_CHOICE });
}

function cancelLoad(): void {
  if (state.modelState !== 'loading') return;
  engine.send({ type: 'cancel-load', modelId: state.modelId });
  const back = dl.previous || smallModel().id;
  toast('Download cancelled');
  if (back !== state.modelId) void loadModel(back);
}

async function removeDownloaded(m: ModelEntry): Promise<void> {
  try {
    const cache = await caches.open('boop-models-v1');
    for (const req of await cache.keys()) if (req.url.includes(`/models/${m.id}/`)) await cache.delete(req);
    store.markDownloaded(m.id, false);
    toast(`${m.name}'s files were removed from this browser`);
  } catch {
    toast("Couldn't remove the files");
  }
}

function updateComposer(): void {
  const ready = state.modelState === 'ready';
  const busy = state.generating !== null;
  el.sendBtn.hidden = busy;
  el.stopBtn.hidden = !busy;
  el.sendBtn.disabled = !ready || !el.input.value.trim();
  el.input.placeholder = ready ? `Say something to ${currentModel()?.name ?? 'Boop'}…` : state.modelState === 'loading' ? 'Boop is waking up…' : 'Boop is asleep. Try loading it again.';
  el.composer.classList.toggle('is-busy', busy);
  document.querySelectorAll<HTMLButtonElement>('.chip').forEach((c) => (c.disabled = !ready || busy));
  el.welcomeMascot.querySelector('.mascot')?.classList.toggle('is-thinking', busy);
}

/* ---------- settings & info ---------- */

const sliders = [
  { id: 'temperature', key: 'temperature', fmt: (v: number) => v.toFixed(2) },
  { id: 'top-k', key: 'topK', fmt: (v: number) => String(v) },
  { id: 'max-chars', key: 'maxNewChars', fmt: (v: number) => `${v}` },
  { id: 'memory', key: 'memoryTurns', fmt: (v: number) => (v === 1 ? '1 exchange' : `${v} exchanges`) },
] as const;

function modelDefaults(): Settings {
  const d = currentModel()?.samplingDefaults;
  return { temperature: d?.temperature ?? 0.7, topK: d?.top_k ?? 15, maxNewChars: d?.max_new_chars ?? 300, memoryTurns: d?.memory_turns ?? 3 };
}

function syncSettingsForm(): void {
  for (const s of sliders) {
    const input = $<HTMLInputElement>(s.id);
    input.value = String(state.settings[s.key]);
    $(`${s.id}-out`).textContent = s.fmt(state.settings[s.key]);
  }
}

function renderInfo(): void {
  const m = currentModel();
  if (!m) return;
  const li = (s: string) => `<li>${s}</li>`;
  const mb = (m.weightsBytes / 1e6).toFixed(1);
  const load = state.loadInfo
    ? `Loaded ${state.loadInfo.fromCache ? 'from this browser\'s cache' : 'from the web'} in ${(state.loadInfo.loadMs / 1000).toFixed(1)} s` +
      (state.loadInfo.backend ? `, running on ${BACKEND_NAMES[state.loadInfo.backend] ?? state.loadInfo.backend}.` : '.')
    : 'Not loaded yet.';
  el.infoBody.innerHTML = `
    <div class="info-hero">${mascotSvg({ size: 64, label: '' })}
      <div><h3>${m.name} <span class="tag">v${m.version}</span></h3><p>${m.summary}</p></div>
    </div>
    <dl class="facts">
      <div><dt>Parameters</dt><dd>${nf.format(m.parameters)}</dd></div>
      <div><dt>Download</dt><dd>${mb} MB, once${store.isDownloaded(m.id) ? ' (saved for offline use)' : ''}</dd></div>
      <div><dt>Generation</dt><dd>Boop ${m.generation}</dd></div>
      <div><dt>Engine</dt><dd>${engine.mode === 'worker' ? 'Web Worker' : 'Main thread'}${state.loadInfo?.backend ? `, ${BACKEND_SHORT[state.loadInfo.backend] ?? state.loadInfo.backend}` : ''}</dd></div>
    </dl>
    <p class="private"><span>${icons.lock}</span>${m.name} runs entirely on your device, in Boop's own engine. Your messages are never sent anywhere, and your chats are stored only in this browser. ${load}</p>
    <h4>Limitations</h4>
    <ul class="limits">${m.limitations.map(li).join('')}</ul>
    <p class="info-links">
      <a href="${m.links.modelCard}" target="_blank" rel="noopener">${icons.book}Model card</a>
      <a href="${m.links.release}" target="_blank" rel="noopener">${icons.box}Download the model</a>
      <a href="https://github.com/EvrenPhoenix/Boop" target="_blank" rel="noopener">${icons.github}Source code</a>
    </p>
    <p class="credit">Boop is created and maintained by <strong>Evren Phoenix</strong>.</p>
    <p><button type="button" class="text-btn" id="remove-files">${icons.trash}<span>Remove ${m.name}'s downloaded files</span></button></p>`;
  el.infoBody.querySelector('#remove-files')?.addEventListener('click', () => void removeDownloaded(m));
}

/* ---------- input ---------- */

function autoSize(): void {
  el.input.style.height = 'auto';
  el.input.style.height = `${Math.min(el.input.scrollHeight, 160)}px`;
  updateComposer();
}

/* ---------- start ---------- */

async function init(): Promise<void> {
  fillIcons();
  applyTheme((document.documentElement.dataset.theme as 'light' | 'dark') ?? 'light');

  el.themeBtn.addEventListener('click', () => {
    const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    applyTheme(t);
    store.saveTheme(t);
  });
  el.menuBtn.addEventListener('click', () => setSidebar(true));
  $('sidebar-close').addEventListener('click', () => setSidebar(false));
  el.scrim.addEventListener('click', () => setSidebar(false));
  $('new-chat').addEventListener('click', () => {
    newChat();
    setSidebar(false);
  });
  $('clear-history').addEventListener('click', async () => {
    if (!state.conversations.length) return toast('There are no chats to delete');
    if (await confirmAction('Delete all chats?', 'Every chat saved in this browser will be removed. This cannot be undone.', 'Delete all')) {
      if (state.generating) stopGeneration();
      state.conversations = [];
      store.clearConversations();
      openConversation(null);
      toast('All chats deleted');
    }
  });
  el.composer.addEventListener('submit', (ev) => {
    ev.preventDefault();
    send(el.input.value);
  });
  el.input.addEventListener('input', autoSize);
  el.input.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing) {
      ev.preventDefault();
      send(el.input.value);
    }
  });
  el.stopBtn.addEventListener('click', stopGeneration);
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape' && state.generating && !document.querySelector('dialog[open]')) stopGeneration();
  });
  document.querySelectorAll<HTMLButtonElement>('.chip').forEach((c) =>
    c.addEventListener('click', () => send(c.textContent ?? '')),
  );
  el.welcomeMascot.addEventListener('click', () => {
    const m = el.welcomeMascot.querySelector('.mascot');
    m?.classList.remove('is-booped');
    void (m as SVGElement | null)?.getBoundingClientRect();
    m?.classList.add('is-booped');
  });
  $('retry-load').addEventListener('click', () => void loadModel(state.modelId));
  el.loaderCancel.addEventListener('click', cancelLoad);
  el.modelSelect.addEventListener('change', () => {
    if (state.generating) stopGeneration();
    void loadModel(el.modelSelect.value);
  });

  $('settings-btn').addEventListener('click', () => {
    syncSettingsForm();
    el.settingsDialog.showModal();
  });
  for (const s of sliders) {
    $<HTMLInputElement>(s.id).addEventListener('input', (ev) => {
      const v = Number((ev.target as HTMLInputElement).value);
      (state.settings as unknown as Record<string, number>)[s.key] = v;
      $(`${s.id}-out`).textContent = s.fmt(v);
      store.saveSettings(state.settings);
    });
  }
  $('reset-settings').addEventListener('click', () => {
    state.settings = modelDefaults();
    store.saveSettings(state.settings);
    syncSettingsForm();
  });
  $('info-btn').addEventListener('click', () => {
    renderInfo();
    el.infoDialog.showModal();
  });
  $('info-close').addEventListener('click', () => el.infoDialog.close());
  for (const d of [el.settingsDialog, el.infoDialog, el.confirmDialog]) {
    d.addEventListener('click', (ev) => {
      if (ev.target === d) d.close(); // click on the backdrop
    });
  }

  state.conversations = store.loadConversations();
  renderChatList();
  renderConversation();

  try {
    const res = await fetch(`${BASE}models/registry.json`, { cache: 'no-cache' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.models = ((await res.json()) as { models: ModelEntry[] }).models;
    if (!state.models.length) throw new Error('no models are listed');
  } catch (err) {
    state.modelState = 'error';
    el.modelErrorText.textContent = `The list of models couldn't be loaded (${(err as Error).message}). Check your connection and try again.`;
    $('retry-load').onclick = () => location.reload();
    updateModelState();
    return;
  }
  for (const m of state.models) {
    const o = document.createElement('option');
    o.value = m.id;
    o.textContent = `${m.name} · ${m.parameters >= 1e6 ? (m.parameters / 1e6).toFixed(1) + 'M' : nf.format(m.parameters)}` +
      (m.weightsBytes > 20e6 ? ` · ${mbs(m.weightsBytes)}` : '') + (m.candidate ? ' · candidate' : '');
    el.modelSelect.append(o);
  }
  el.modelSelect.disabled = state.models.length < 2;
  const saved = store.loadModel();
  const initial = state.models.find((m) => m.id === saved) ?? state.models.find((m) => m.default) ?? state.models[0];
  state.modelId = initial.id;
  state.settings = { ...modelDefaults(), ...store.loadSettings() };

  engine = await createEngineClient();
  engine.onEvent(onEngineEvent);
  void loadModel(initial.id);
  if ('serviceWorker' in navigator && import.meta.env.PROD) {
    navigator.serviceWorker.register(`${BASE}sw.js`, { scope: BASE }).catch(() => { /* offline support is optional */ });
  }
}

void init();
