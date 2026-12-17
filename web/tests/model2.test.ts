// Boop 2 browser engine (format 4) against PyTorch on a tiny random-weight fixture
// (scripts/make_model2_fixture.py). The real model's parity fixture comes from the TPU.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { Bpe2Tokenizer } from '../src/engine/bpe2';
import { boundedPrompt } from '../src/engine/host2';
import { arenaBytes, Boop2Model, readTensor, SimdArena, type QMatrix } from '../src/engine/model2';
import type { ManifestV4 } from '../src/engine/types';

const dir = resolve(dirname(fileURLToPath(import.meta.url)), 'fixtures', 'boop2-tiny');
const ref = JSON.parse(readFileSync(resolve(dir, 'reference.json'), 'utf8'));

function load(fmt: string, simd = false) {
  const man = JSON.parse(readFileSync(resolve(dir, `boop2-tiny.${fmt}.manifest.json`), 'utf8')) as ManifestV4;
  const stream = new Uint8Array(man.total_bytes);
  for (const s of man.shards) {
    const b = readFileSync(resolve(dir, s.file));
    expect(createHash('sha256').update(b).digest('hex')).toBe(s.sha256);
    stream.set(b, s.offset);
  }
  const t = new Map<string, QMatrix | Float32Array>();
  const arena = simd ? SimdArena.create(arenaBytes(man.tensors), Math.max(man.config.vocab, man.config.ffn, man.config.width)) : null;
  for (const e of man.tensors) t.set(e.name, readTensor(e, stream, arena));
  const tokFile = readFileSync(resolve(dir, man.tokenizer.file));
  expect(createHash('sha256').update(tokFile).digest('hex')).toBe(man.tokenizer.sha256);
  return { man, model: new Boop2Model(man.config, t), tok: new Bpe2Tokenizer(JSON.parse(tokFile.toString('utf8'))) };
}

describe.each([['f32', false], ['int8', false], ['int4', false], ['int8', true], ['int4', true]])('Boop 2 engine, %s weights, SIMD %s', (fmt, simd) => {
  const { model, tok } = load(fmt as string, simd as boolean);
  const want = ref.formats[fmt as string];
  it('builds the same prompt ids', () => {
    const turns = ref.turns.map(([role, text]: [string, string]) => ({ role, text }));
    expect(tok.chat(turns)).toEqual(ref.prompt_ids);
  });
  it('matches PyTorch logits and greedy tokens', () => {
    model.reset();
    const lg = model.extend(ref.prompt_ids);
    let maxd = 0, maxv = 0;
    for (let i = 0; i < lg.length; i++) { maxd = Math.max(maxd, Math.abs(lg[i] - want.logits[i])); maxv = Math.max(maxv, Math.abs(want.logits[i])); }
    expect(maxd / maxv).toBeLessThan(1e-4);
    const out: number[] = [];
    let l = lg;
    for (let k = 0; k < want.greedy.length; k++) {
      let b = 0;
      for (let i = 1; i < l.length; i++) if (l[i] > l[b]) b = i;
      out.push(b);
      l = model.step(b)!;
    }
    expect(out).toEqual(want.greedy);
  });
  it('reuses a cached prefix exactly', () => {
    model.reset();
    const a = Float32Array.from(model.extend(ref.prompt_ids));
    const keep = model.reuse(ref.prompt_ids);
    expect(keep).toBe(ref.prompt_ids.length - 1);
    const b = model.extend(ref.prompt_ids.slice(keep));
    expect(Array.from(b)).toEqual(Array.from(a));
  });
});

it('the SIMD kernel validates in this runtime', () => {
  expect(SimdArena.supported()).toBe(true);
});

describe('context bounding', () => {
  const { tok } = load('int4');
  it('drops whole earliest exchanges to fit', () => {
    const turns = Array.from({ length: 40 }, (_, i) => ({ role: (i % 2 ? 'assistant' : 'user') as 'user' | 'assistant', text: `message number ${i} with some words` }));
    const ids = boundedPrompt(tok, turns, 128, 32);
    expect(ids.length).toBeLessThanOrEqual(96);
    expect(ids[0]).toBe(2); // still starts with the system turn
    expect(tok.decode(ids)).toContain('message number 39');
  });
});
