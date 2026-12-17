// Bundled into the WebGPU browser test (e2e/gpu.spec.ts): runs the GPU engine on the tiny fixture.
import { GpuBoop2Model, requestGpu } from '../../src/engine/gpu2';
import type { ManifestV4 } from '../../src/engine/types';

async function loadStream(base: string, man: ManifestV4): Promise<Uint8Array> {
  const stream = new Uint8Array(man.total_bytes);
  for (const s of man.shards) stream.set(new Uint8Array(await (await fetch(base + s.file)).arrayBuffer()), s.offset);
  return stream;
}

const argmax = (a: Float32Array) => { let b = 0; for (let i = 1; i < a.length; i++) if (a[i] > a[b]) b = i; return b; };

(globalThis as unknown as { gpuParity: unknown }).gpuParity = async (base: string, fmt: string, promptIds: number[], steps: number) => {
  const man = (await (await fetch(`${base}boop2-tiny.${fmt}.manifest.json`)).json()) as ManifestV4;
  const dev = await requestGpu(true);
  if (!dev) return { error: 'no WebGPU device' };
  const m = await GpuBoop2Model.create(dev, man.config, man.tensors, await loadStream(base, man));
  const t0 = performance.now();
  const logits = await m.extend(promptIds);
  const greedy: number[] = [];
  let l = logits;
  for (let k = 0; k < steps; k++) { const b = argmax(l); greedy.push(b); l = (await m.step(b))!; }
  // safe prefix reuse: re-reading only the last prompt token gives the same logits
  m.reset();
  const a = await m.extend(promptIds);
  const keep = m.reuse(promptIds);
  const b = await m.extend(promptIds.slice(keep));
  let reuseDiff = 0;
  for (let i = 0; i < a.length; i++) reuseDiff = Math.max(reuseDiff, Math.abs(a[i] - b[i]));
  // single-token steps agree with a block read
  m.reset();
  for (const id of promptIds.slice(0, -1)) await m.step(id, false);
  const c = (await m.step(promptIds[promptIds.length - 1]))!;
  let stepDiff = 0;
  for (let i = 0; i < a.length; i++) stepDiff = Math.max(stepDiff, Math.abs(a[i] - c[i]));
  const ms = performance.now() - t0;
  m.dispose();
  return { logits: Array.from(logits), greedy, keep, reuseDiff, stepDiff, ms };
};
