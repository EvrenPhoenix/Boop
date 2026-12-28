/** Boop's chat app: the conversation, the model and the engine. The interface pieces live in ui/. */
import './styles.css';

import { createEngineClient, type EngineClient } from './engine/client';
import { randomSeed } from './engine/sampler';
import type { HostEvent } from './engine/types';
import { LARGE_DOWNLOAD, megabytes, type ModelEntry } from './models';
import { chatPrompt, cleanUserText, type Exchange } from './prompt';
import { newId, store, type Conversation, type Message, type Settings } from './storage';
import { applyTheme, initSettings, modelDefaults, renderInfo, type LoadInfo } from './ui/dialogs';
import { $, isNarrow } from './ui/dom';
import { announce, confirmAction, toast } from './ui/feedback';
import { fillIcons } from './ui/icons';
import { messageEl, setReplyText, updateReply, type ReplyContext } from './ui/messages';
import { initHistory, initSidebar, renderHistory, setSidebar } from './ui/sidebar';

const BASE = import.meta.env.BASE_URL;
const nf = new Intl.NumberFormat('en-GB');

const el = {
  app: $('app'),
  modelSelect: $<HTMLSelectElement>('model-select'),
  loader: $('loader'),
  loaderLabel: $('loader-label'),
  loaderPct: $('loader-pct'),
  loaderBar: $('loader-bar'),
  loaderCancel: $<HTMLButtonElement>('loader-cancel'),
  modelError: $('model-error'),
  modelErrorText: $('model-error-text'),
  conversation: $('conversation'),
  welcome: $('welcome'),
  chips: $('chips'),
  messages: $<HTMLOListElement>('messages'),
  toBottom: $<HTMLButtonElement>('to-bottom'),
  composer: $<HTMLFormElement>('composer'),
  input: $<HTMLTextAreaElement>('input'),
  sendBtn: $<HTMLButtonElement>('send-btn'),
  stopBtn: $<HTMLButtonElement>('stop-btn'),
  infoDialog: $<HTMLDialogElement>('info-dialog'),
};

const state = {
  models: [] as ModelEntry[],
  modelId: '',
  modelState: 'loading' as 'loading' | 'ready' | 'error',
  loadInfo: null as LoadInfo | null,
  conversations: [] as Conversation[],
  currentId: null as string | null,
  generating: null as null | { convId: string; msgId: string },
  settings: modelDefaults(undefined) as Settings,
};

let engine: EngineClient;

const currentModel = () => state.models.find((m) => m.id === state.modelId);
const currentConversation = () => state.conversations.find((c) => c.id === state.currentId);
const modelName = (id?: string) => state.models.find((m) => m.id === id)?.name ?? 'Boop';

function save(): void {
  if (!store.saveConversations(state.conversations)) toast("Couldn't save: this browser's storage is full or turned off.");
}

/* ---------- messages ---------- */

function replyContext(conv: Conversation, m: Message): ReplyContext {
  return {
    modelName: modelName(m.meta?.modelId),
    isLast: conv.messages[conv.messages.length - 1]?.id === m.id,
    canRegenerate: state.modelState === 'ready' && state.generating === null,
    onRegenerate: () => regenerate(conv.id, m.id),
  };
}

const render = (conv: Conversation, m: Message) => messageEl(m, m.role === 'boop' ? replyContext(conv, m) : undefined);

/** Refresh every reply's actions (only the last offers Regenerate). */
function refreshReplies(conv: Conversation): void {
  el.messages.querySelectorAll<HTMLLIElement>('.msg--boop').forEach((li) => {
    const m = conv.messages.find((x) => x.id === li.dataset.id);
    if (m) updateReply(li, m, replyContext(conv, m));
  });
}

/** A new chat centres the composer; a started one docks it at the bottom. */
function setEmpty(empty: boolean): void {
  el.app.classList.toggle('is-empty', empty);
  el.welcome.hidden = !empty;
  el.chips.hidden = !empty;
  el.messages.hidden = empty;
}

function renderConversation(): void {
  const conv = currentConversation();
  el.messages.innerHTML = '';
  setEmpty(!conv || conv.messages.length === 0);
  if (conv) for (const m of conv.messages) el.messages.append(render(conv, m));
  scrollToBottom(true);
}

function isNearBottom(): boolean {
  const c = el.conversation;
  return c.scrollHeight - c.scrollTop - c.clientHeight < 120;
}

function scrollToBottom(force = false): void {
  if (force || isNearBottom()) el.conversation.scrollTop = el.conversation.scrollHeight;
  updateToBottom();
}

function updateToBottom(): void {
  el.toBottom.hidden = el.messages.hidden || isNearBottom();
}

/* ---------- conversations ---------- */

const renderChatList = () => renderHistory(state.conversations, state.currentId);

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

/** Save a chat as a Markdown file on this device (no network involved). */
function exportConversation(c: Conversation): void {
  const lines = [`# ${c.title}`, '', `Exported from Boop on ${new Date().toLocaleString('en-GB')}.`, ''];
  for (const m of c.messages) lines.push(`**${m.role === 'user' ? 'You' : modelName(m.meta?.modelId)}:** ${m.text}`, '');
  const blob = new Blob([lines.join('\n')], { type: 'text/markdown' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${c.title.replace(/[^\w -]+/g, '').trim().slice(0, 40) || 'boop-chat'}.md`;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  toast('Chat exported');
}

async function clearHistory(): Promise<void> {
  if (!state.conversations.length) return toast('There are no chats to delete');
  if (!(await confirmAction('Delete all chats?', 'Every chat saved in this browser will be removed. This cannot be undone.', 'Delete all'))) return;
  if (state.generating) stopGeneration();
  state.conversations = [];
  store.clearConversations();
  openConversation(null);
  toast('All chats deleted');
}

function newChat(): void {
  if (state.generating) stopGeneration();
  openConversation(null);
  if (isNarrow()) setSidebar(false);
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
  el.messages.append(render(conv, boopMsg));
  refreshReplies(conv);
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
  }
  const msg: Message = { id: newId(), role: 'user', text, createdAt: Date.now() };
  conv.messages.push(msg);
  setEmpty(false);
  el.messages.append(render(conv, msg));
  el.input.value = '';
  autoSize();
  startGeneration(conv, conv.messages.length - 1);
  renderChatList();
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
    if (li) setReplyText(li, found.msg.text);
  }
  pendingText.clear();
  if (follow) scrollToBottom(true);
  else updateToBottom();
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
    refreshReplies(conv);
    scrollToBottom();
  }
  renderChatList();
  updateComposer();
  if (msg.text) announce(`Boop says: ${msg.text}`);
}

/** ?backend=wasm or ?backend=webgpu overrides the automatic choice (for comparisons and testing). */
const BACKEND_CHOICE = ((b) => (b === 'wasm' || b === 'webgpu' ? b : 'auto'))(new URLSearchParams(location.search).get('backend')) as 'auto' | 'wasm' | 'webgpu';

function onEngineEvent(e: HostEvent): void {
  switch (e.type) {
    case 'progress': {
      if (e.modelId !== state.modelId) return;
      const labels = { manifest: 'Loading Boop…', weights: 'Downloading Boop…', verifying: 'Checking the model file…', building: 'Almost ready…' };
      const pct = e.phase === 'weights' ? Math.round((e.loaded / e.total) * 100) : e.phase === 'manifest' ? 0 : 100;
      el.loaderLabel.textContent = labels[e.phase];
      if (e.phase === 'weights' && e.total > 5e6) {
        const now = performance.now();
        dl.samples.push([now, e.loaded]);
        while (dl.samples.length > 2 && now - dl.samples[0][0] > 4000) dl.samples.shift();
        const [t0, b0] = dl.samples[0];
        const rate = now - t0 > 500 ? ((e.loaded - b0) / (now - t0)) * 1000 : 0;
        const left = rate > 0 ? Math.ceil((e.total - e.loaded) / rate) : null;
        el.loaderLabel.textContent = `Downloading ${megabytes(e.loaded)} of ${megabytes(e.total)}` +
          (rate > 0 ? ` · ${megabytes(rate)}/s` : '') + (left !== null ? ` · about ${left < 90 ? `${left} s` : `${Math.round(left / 60)} min`} left` : '');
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
  updateComposer();
  renderConversation();
}

const dl = { samples: [] as [number, number][], previous: '' };

/** A model small enough to load without asking: what the app uses when a large download is declined or cancelled. */
const smallModel = (): ModelEntry => state.models.find((x) => x.weightsBytes <= LARGE_DOWNLOAD) ?? state.models[0];

async function loadModel(id: string): Promise<void> {
  const m = state.models.find((x) => x.id === id) ?? state.models[0];
  if (m.weightsBytes > LARGE_DOWNLOAD && !store.isDownloaded(m.id)) {
    const ok = await confirmAction(`Download ${m.name}?`,
      `${m.name} needs a one-off download of ${megabytes(m.weightsBytes)} from this site. It is then kept in this browser so it works offline. ` +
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
  el.loaderCancel.hidden = !(m.weightsBytes > LARGE_DOWNLOAD);
  state.modelId = m.id;
  state.settings = { ...modelDefaults(m), ...store.loadSettings() };
  state.modelState = 'loading';
  state.loadInfo = null;
  store.saveModel(m.id);
  el.modelSelect.value = m.id;
  el.loaderBar.style.width = '0%';
  el.loaderLabel.textContent = 'Loading Boop…';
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
  el.input.placeholder = ready ? `Message ${currentModel()?.name ?? 'Boop'}` : state.modelState === 'loading' ? 'Boop is loading…' : "Boop isn't loaded. Try again above.";
  el.chips.querySelectorAll<HTMLButtonElement>('.chip').forEach((c) => (c.disabled = !ready || busy));
}

/* ---------- input ---------- */

function autoSize(): void {
  el.input.style.height = 'auto';
  el.input.style.height = `${Math.min(el.input.scrollHeight, 200)}px`;
  updateComposer();
}

/* ---------- start ---------- */

function bindEvents(): void {
  $('new-chat').addEventListener('click', newChat);
  $('top-new-chat').addEventListener('click', newChat);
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
  el.toBottom.addEventListener('click', () => scrollToBottom(true));
  el.conversation.addEventListener('scroll', updateToBottom, { passive: true });
  document.addEventListener('keydown', (ev) => {
    if (document.querySelector('dialog[open]')) return;
    if (ev.key === 'Escape' && state.generating) stopGeneration();
    else if (ev.key === 'Escape' && el.app.classList.contains('sidebar-open')) setSidebar(false);
    else if ((ev.ctrlKey || ev.metaKey) && ev.shiftKey && ev.key.toLowerCase() === 'o') {
      ev.preventDefault();
      newChat();
    }
  });
  el.chips.querySelectorAll<HTMLButtonElement>('.chip').forEach((c) => c.addEventListener('click', () => send(c.textContent ?? '')));
  $('retry-load').addEventListener('click', () => void loadModel(state.modelId));
  el.loaderCancel.addEventListener('click', cancelLoad);
  el.modelSelect.addEventListener('change', () => {
    if (state.generating) stopGeneration();
    void loadModel(el.modelSelect.value);
  });
  $('info-btn').addEventListener('click', () => {
    const m = currentModel();
    if (!m) return;
    renderInfo(m, state.loadInfo, engine.mode, () => void removeDownloaded(m));
    el.infoDialog.showModal();
  });
  $('info-close').addEventListener('click', () => el.infoDialog.close());
  document.querySelectorAll('dialog').forEach((d) =>
    d.addEventListener('click', (ev) => {
      if (ev.target === d) d.close(); // a click on the backdrop
    }),
  );
}

async function init(): Promise<void> {
  fillIcons();
  applyTheme(store.loadTheme() ?? 'system');
  initSidebar();
  initHistory({
    open: (id) => {
      openConversation(id);
      if (isNarrow()) setSidebar(false);
    },
    remove: async (c) => {
      if (await confirmAction('Delete this chat?', `'${c.title}' will be removed from this browser.`)) deleteConversation(c.id);
    },
    rename: (c, title) => {
      if (c.title !== title) {
        c.title = title;
        save();
      }
      renderChatList();
    },
    export: exportConversation,
  });
  initSettings({
    get: () => state.settings,
    set: (s) => {
      state.settings = s;
      store.saveSettings(s);
    },
    defaults: () => modelDefaults(currentModel()),
    clearHistory: () => void clearHistory(),
  });
  bindEvents();

  state.conversations = store.loadConversations();
  renderChatList();
  renderConversation();
  updateComposer();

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
    o.textContent = m.name + (m.candidate ? ' (candidate)' : '');
    o.title = `${nf.format(m.parameters)} parameters, ${megabytes(m.weightsBytes)}`;
    el.modelSelect.append(o);
  }
  el.modelSelect.disabled = state.models.length < 2;
  const saved = store.loadModel();
  const initial = state.models.find((m) => m.id === saved) ?? state.models.find((m) => m.default) ?? state.models[0];
  state.modelId = initial.id;
  state.settings = { ...modelDefaults(initial), ...store.loadSettings() };

  engine = await createEngineClient();
  engine.onEvent(onEngineEvent);
  void loadModel(initial.id);
  if ('serviceWorker' in navigator && import.meta.env.PROD) {
    navigator.serviceWorker.register(`${BASE}sw.js`, { scope: BASE }).catch(() => { /* offline support is optional */ });
  }
}

void init();
