/**
 * The app's handle on the engine. Prefers a Web Worker; falls back to running
 * the same host on the main thread (slower to respond, but it works) if the
 * browser cannot start a module worker.
 */

import type { HostEvent, HostRequest } from './types';

export type Listener = (e: HostEvent) => void;

export interface EngineClient {
  readonly mode: 'worker' | 'main-thread';
  send(msg: HostRequest): void;
  onEvent(fn: Listener): void;
}

export async function createEngineClient(): Promise<EngineClient> {
  const listeners: Listener[] = [];
  const emit = (e: HostEvent) => listeners.forEach((fn) => fn(e));
  try {
    const worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module', name: 'boop-engine' });
    worker.onmessage = (e: MessageEvent<HostEvent>) => emit(e.data);
    worker.onerror = (e) => {
      e.preventDefault();
      emit({ type: 'error', message: `The engine stopped unexpectedly: ${e.message || 'unknown error'}`, recoverable: true });
    };
    return { mode: 'worker', send: (m) => worker.postMessage(m), onEvent: (fn) => listeners.push(fn) };
  } catch {
    const { createHost } = await import('./host');
    const host = createHost((e) => setTimeout(() => emit(e), 0));
    return { mode: 'main-thread', send: (m) => host.handle(m), onEvent: (fn) => listeners.push(fn) };
  }
}
