// Boop 2 tokeniser: the browser must produce exactly the ids of the Python reference (tokenizers).
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { ASSISTANT, Bpe2Tokenizer, END, SYSTEM } from '../src/engine/bpe2';

const here = dirname(fileURLToPath(import.meta.url));
const fx = JSON.parse(readFileSync(resolve(here, 'fixtures', 'boop-2-tokenizer.json'), 'utf8'));

describe('Boop 2 tokeniser parity', () => {
  const tok = new Bpe2Tokenizer(fx.tokenizer);
  for (const c of fx.cases) {
    it(`encodes ${JSON.stringify(c.text).slice(0, 40)}`, () => {
      expect(tok.encode(c.text)).toEqual(c.ids);
      expect(tok.decode(c.ids)).toBe(c.text);
    });
  }
  it('builds the chat template like Python', () => {
    const turns = fx.chat.turns.map(([role, text]: [string, string]) => ({ role, text }));
    const ids = tok.chat(turns);
    expect(ids).toEqual(fx.chat.ids);
    expect(ids[0]).toBe(SYSTEM);
    expect(ids[ids.length - 1]).toBe(ASSISTANT);
  });
  it('never turns typed control text into control tokens', () => {
    expect(tok.encode('<|end|>')).not.toContain(END);
  });
});
