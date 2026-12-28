/** The settings dialog and the 'About this model' dialog. */
import type { EngineClient } from '../engine/client';
import { megabytes, type ModelEntry } from '../models';
import { store, type Settings, type Theme } from '../storage';
import { $ } from './dom';
import { fillIcons } from './icons';

const nf = new Intl.NumberFormat('en-GB');
const BACKEND_NAMES: Record<string, string> = { webgpu: 'the graphics processor (WebGPU)', 'wasm-simd': 'the processor (WebAssembly SIMD)', js: 'the processor (JavaScript)' };
const BACKEND_SHORT: Record<string, string> = { webgpu: 'WebGPU', 'wasm-simd': 'WebAssembly SIMD', js: 'JavaScript' };

export function modelDefaults(m: ModelEntry | undefined): Settings {
  const d = m?.samplingDefaults;
  return { temperature: d?.temperature ?? 0.7, topK: d?.top_k ?? 15, maxNewChars: d?.max_new_chars ?? 300, memoryTurns: d?.memory_turns ?? 3 };
}

/* ---------- theme ---------- */

const darkQuery = window.matchMedia('(prefers-color-scheme: dark)');

export function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme === 'system' ? (darkQuery.matches ? 'dark' : 'light') : theme;
}

/* ---------- settings ---------- */

const sliders = [
  { id: 'temperature', key: 'temperature', fmt: (v: number) => v.toFixed(2) },
  { id: 'top-k', key: 'topK', fmt: (v: number) => String(v) },
  { id: 'max-chars', key: 'maxNewChars', fmt: (v: number) => String(v) },
  { id: 'memory', key: 'memoryTurns', fmt: (v: number) => (v === 1 ? '1 exchange' : `${v} exchanges`) },
] as const;

export interface SettingsHost {
  get: () => Settings;
  set: (s: Settings) => void;
  defaults: () => Settings;
  clearHistory: () => void;
}

export function initSettings(host: SettingsHost): void {
  const dialog = $<HTMLDialogElement>('settings-dialog');
  const sync = () => {
    const s = host.get();
    for (const x of sliders) {
      $<HTMLInputElement>(x.id).value = String(s[x.key]);
      $(`${x.id}-out`).textContent = x.fmt(s[x.key]);
    }
  };
  $('settings-btn').addEventListener('click', () => {
    sync();
    const theme = store.loadTheme() ?? 'system';
    dialog.querySelector<HTMLInputElement>(`input[name=theme][value=${theme}]`)!.checked = true;
    dialog.showModal();
  });
  dialog.querySelectorAll<HTMLInputElement>('input[name=theme]').forEach((radio) =>
    radio.addEventListener('change', () => {
      const theme = radio.value as Theme;
      store.saveTheme(theme);
      applyTheme(theme);
    }),
  );
  darkQuery.addEventListener('change', () => applyTheme(store.loadTheme() ?? 'system'));
  for (const x of sliders) {
    $<HTMLInputElement>(x.id).addEventListener('input', (ev) => {
      const v = Number((ev.target as HTMLInputElement).value);
      host.set({ ...host.get(), [x.key]: v });
      $(`${x.id}-out`).textContent = x.fmt(v);
    });
  }
  $('reset-settings').addEventListener('click', () => {
    host.set(host.defaults());
    sync();
  });
  $('clear-history').addEventListener('click', () => {
    dialog.close();
    host.clearHistory();
  });
}

/* ---------- about ---------- */

export interface LoadInfo {
  fromCache: boolean;
  loadMs: number;
  backend?: string;
}

export function renderInfo(m: ModelEntry, load: LoadInfo | null, mode: EngineClient['mode'], onRemove: () => void): void {
  const loaded = load
    ? `Loaded ${load.fromCache ? "from this browser's cache" : 'from the web'} in ${(load.loadMs / 1000).toFixed(1)} s` +
      (load.backend ? `, running on ${BACKEND_NAMES[load.backend] ?? load.backend}.` : '.')
    : 'Not loaded yet.';
  const body = $('info-body');
  body.innerHTML = `
    <h3 class="info-name">${m.name} <span class="tag">v${m.version}</span></h3>
    <p class="info-summary">${m.summary}</p>
    <dl class="facts">
      <div><dt>Parameters</dt><dd>${nf.format(m.parameters)}</dd></div>
      <div><dt>Download</dt><dd>${megabytes(m.weightsBytes)}, once${store.isDownloaded(m.id) ? ' (saved for offline use)' : ''}</dd></div>
      <div><dt>Generation</dt><dd>Boop ${m.generation}</dd></div>
      <div><dt>Engine</dt><dd>${mode === 'worker' ? 'Web Worker' : 'Main thread'}${load?.backend ? `, ${BACKEND_SHORT[load.backend] ?? load.backend}` : ''}</dd></div>
    </dl>
    <p class="private">${m.name} runs entirely on your device, in Boop's own engine. Your messages are never sent anywhere, and your chats are stored only in this browser. ${loaded}</p>
    <h4>Limitations</h4>
    <ul class="limits">${m.limitations.map((s) => `<li>${s}</li>`).join('')}</ul>
    <p class="info-links">
      <a href="${m.links.modelCard}" target="_blank" rel="noopener">Model card</a>
      <a href="${m.links.release}" target="_blank" rel="noopener">Download the model</a>
      <a href="https://github.com/EvrenPhoenix/Boop" target="_blank" rel="noopener">Source code</a>
      <a href="https://github.com/EvrenPhoenix/Boop/tree/main/docs" target="_blank" rel="noopener">Documentation</a>
    </p>
    <p class="info-credit">Boop is created and maintained by <strong>Evren Phoenix</strong>.</p>
    <button type="button" class="link-btn is-danger" id="remove-files">Remove ${m.name}'s downloaded files</button>`;
  fillIcons(body);
  body.querySelector('#remove-files')!.addEventListener('click', onRemove);
}
