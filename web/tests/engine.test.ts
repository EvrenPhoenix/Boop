// The browser engine must reproduce the original PyTorch models.
// Fixtures come from scripts/make_parity_fixtures.py (PyTorch + src/boop/reference.py).
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { BPETokenizer } from '../src/engine/bpe';
import { BoopModel, erf } from '../src/engine/model';
import { SwiGLUModel } from '../src/engine/model17';
import { Mulberry32, sample } from '../src/engine/sampler';
import { generateText } from '../src/engine/session';
import { CharTokenizer } from '../src/engine/tokenizer';
import type { BrowserManifest } from '../src/engine/types';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '..', '..');

// One fixture per released model: web/tests/fixtures/<model id>-parity.json.
const registry = JSON.parse(readFileSync(resolve(repo, 'models', 'registry.json'), 'utf8'));
const fixtureFiles = readdirSync(resolve(here, 'fixtures')).filter((f) => f.endsWith('-parity.json')).sort();

// The browser weights the site actually loads: the registry's manifest (float32, or int8 where adopted).
function load(modelId: string) {
  const path = resolve(repo, registry.models.find((m: { id: string }) => m.id === modelId).browser_manifest);
  const dir = dirname(path);
  const manifest: BrowserManifest = JSON.parse(readFileSync(path, 'utf8'));
  const binBytes = readFileSync(resolve(dir, manifest.weights.file));
  const buffer = binBytes.buffer.slice(binBytes.byteOffset, binBytes.byteOffset + binBytes.byteLength);
  const t = manifest.tokenizer;
  const model = t.type === 'byte-bpe' ? new SwiGLUModel(manifest, buffer as ArrayBuffer) : new BoopModel(manifest, buffer as ArrayBuffer);
  const tok = t.type === 'byte-bpe' ? new BPETokenizer(t.merges) : new CharTokenizer(t.chars, t.type);
  return { manifest, binBytes, model, tok };
}

it('has a parity fixture for Boop-1', () => {
  expect(fixtureFiles).toContain('boop-1-parity.json');
});

describe('maths helpers', () => {
  it('erf is accurate', () => {
    for (const [x, v] of [[0, 0], [0.5, 0.5204998778], [1, 0.8427007929], [-2, -0.995322265], [3, 0.9999779095]]) {
      expect(Math.abs(erf(x) - v)).toBeLessThan(2e-7);
    }
  });

  it('greedy sampling picks the largest logit', () => {
    expect(sample([0.1, 3, -1, 2.9], 0, 0, new Mulberry32(1))).toBe(1);
  });
});

for (const file of fixtureFiles) {
  const fixtures = JSON.parse(readFileSync(resolve(here, 'fixtures', file), 'utf8'));
  const { manifest, binBytes, model, tok } = load(fixtures.model);

  describe(`${fixtures.model}: browser weights`, () => {
    it('match the manifest checksum and the released PyTorch weights', () => {
      expect(createHash('sha256').update(binBytes).digest('hex')).toBe(manifest.weights.sha256);
      expect(manifest.source.sha256).toBe(fixtures.weights_sha256);
    });

    it('hold the number of parameters given in the registry', () => {
      const expected = registry.models.find((m: { id: string }) => m.id === fixtures.model).parameters;
      expect(model.parameterCount).toBe(expected);
      expect(manifest.model.parameters).toBe(expected);
    });

    it('mulberry32 matches the Python implementation bit for bit', () => {
      for (const [seed, values] of Object.entries(fixtures.mulberry32 as Record<string, number[]>)) {
        const r = new Mulberry32(Number(seed));
        expect(values.map(() => r.next())).toEqual(values);
      }
    });
  });

  describe(`${fixtures.model}: chunked prefill`, () => {
    it('gives bit-for-bit the same logits as one token at a time, for any chunk size', () => {
      const ids = tok.encode(fixtures.cases[fixtures.cases.length - 1].prompt).slice(-manifest.config.block_size).slice(0, 150);
      model.reset();
      let single = new Float32Array(0);
      for (const id of ids) single = Float32Array.from(model.step(id));
      for (const chunk of [2, 7, 32, 150]) {
        model.reset();
        let out = new Float32Array(0);
        for (let i = 0; i < ids.length; i += chunk) out = Float32Array.from(model.extend(ids.slice(i, i + chunk)));
        expect(out).toEqual(single);
        // The cache must match too: continuing one token from either state gives identical logits.
        const next = Float32Array.from(model.step(ids[0]));
        model.reset();
        for (const id of ids) model.step(id);
        expect(Float32Array.from(model.step(ids[0]))).toEqual(next);
      }
    });
  });

  if ('reuse' in model) {
    describe(`${fixtures.model}: cache reuse between turns`, () => {
      it('gives bit-for-bit the same logits as a fresh prefill', () => {
        const m = model as SwiGLUModel;
        const ids = tok.encode(fixtures.cases[fixtures.cases.length - 1].prompt).slice(0, 120);
        const fresh = Float32Array.from(m.prefill(ids));
        m.prefill(ids.slice(0, 70).concat([5, 6, 7])); // a different continuation in the cache
        const start = m.reuse(ids);
        expect(start).toBe(70);
        let out = new Float32Array(0);
        for (let i = start; i < ids.length; i += 32) out = Float32Array.from(m.extend(ids.slice(i, i + 32)));
        expect(out).toEqual(fresh);
        expect(m.reuse(ids)).toBe(ids.length - 1); // never the whole window: the last token is re-run
      });
    });
  }

  describe(`${fixtures.model}: parity with PyTorch`, () => {
    for (const c of fixtures.cases) {
      describe(c.name, () => {
        it('logits agree within 1e-4', () => {
          const ids = tok.encode(c.prompt);
          expect(ids.length).toBe(c.prompt_chars);
          const logits = model.prefill(ids.slice(-manifest.config.block_size));
          let worst = 0;
          for (let i = 0; i < logits.length; i++) worst = Math.max(worst, Math.abs(logits[i] - c.logits[i]));
          expect(worst).toBeLessThan(1e-4);
        });

        it('greedy generation is identical', () => {
          const text = generateText(model, tok, c.prompt, {
            temperature: 0, topK: 0, seed: 0, maxNewChars: c.max_new_chars, stopAtNewline: c.stop_at_newline,
          });
          expect(text).toBe(c.greedy);
        });

        for (const s of c.sampled) {
          it(`seeded sampling is identical (seed ${s.seed}, T=${s.temperature}, k=${s.top_k})`, () => {
            const text = generateText(model, tok, c.prompt, {
              temperature: s.temperature, topK: s.top_k, seed: s.seed, maxNewChars: c.max_new_chars,
              stopAtNewline: c.stop_at_newline,
            });
            expect(text).toBe(s.text);
          });
        }
      });
    }
  });
}

describe('repetition penalty (matches evaluations/boop-2/eval2.py adjust)', () => {
  it('penalises repeated, non-exempt ids once each, in float32', async () => {
    const { repetitionPenalty } = await import('../src/engine/sampler');
    const logits = new Float32Array([2, -2, 3, 0.5, 4]);
    const out = repetitionPenalty(logits, [0, 1, 1, 3, 4], 1.3, new Set([4]));
    const r = Math.fround(1.3);
    expect(out[0]).toBe(Math.fround(2 / r));
    expect(out[1]).toBe(Math.fround(-2 * r));
    expect(out[2]).toBe(3);
    expect(out[3]).toBe(Math.fround(0.5 / r));
    expect(out[4]).toBe(4);
    expect(logits[0]).toBe(2);
    expect(repetitionPenalty(logits, [], 1.3, new Set())).toBe(logits);
    expect(repetitionPenalty(logits, [0], 1, new Set())).toBe(logits);
  });
});
