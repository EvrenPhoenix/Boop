/**
 * Byte-level BPE tokeniser for Boop-1.7, identical to src/boop/bpe.py:
 * NFC normalisation, typographic punctuation to ASCII, the same pre-tokeniser
 * pattern, UTF-8 bytes, then merges applied lowest rank first.
 */

const REPLACE: [string, string][] = [
  ['‘', "'"], ['’', "'"], ['“', '"'], ['”', '"'], ['–', '-'], ['—', '-'],
  ['…', '...'], [' ', ' '], ['\r\n', '\n'], ['\r', '\n'],
];

// The Python pattern, written for JavaScript's Unicode mode. Letters are ASCII letters and every
// code point from U+0080 upwards, so accented letters and emoji join words.
const L = 'A-Za-z\\u{80}-\\u{10FFFF}';
const PATTERN = new RegExp(
  "\\n|'(?:s|t|re|ve|m|ll|d|S|T|RE|VE|M|LL|D)(?![A-Za-z])" +
  `| ?[${L}]+|[0-9]| ?[^\\s0-9${L}]+|[^\\S\\n]+(?!\\S)|[^\\S\\n]+`,
  'gu',
);

export function normalise(text: string): string {
  let t = text.normalize('NFC');
  for (const [a, b] of REPLACE) t = t.split(a).join(b);
  return t;
}

export function pieces(text: string): string[] {
  return normalise(text).match(PATTERN) ?? [];
}

export class BPETokenizer {
  /** Decoded text of each token (a token holding part of a character shows U+FFFD), as in Python. */
  readonly chars: string[];
  readonly vocab: Uint8Array[];
  private readonly ranks = new Map<number, number>();
  private readonly merges: [number, number][];
  private readonly cache = new Map<string, number[]>();
  private readonly encoder = new TextEncoder();

  constructor(merges: [number, number][]) {
    this.merges = merges;
    this.vocab = [];
    for (let i = 0; i < 256; i++) this.vocab.push(new Uint8Array([i]));
    merges.forEach(([a, b], i) => {
      const v = new Uint8Array(this.vocab[a].length + this.vocab[b].length);
      v.set(this.vocab[a]);
      v.set(this.vocab[b], this.vocab[a].length);
      this.vocab.push(v);
      this.ranks.set(a * 65536 + b, i);
    });
    const dec = new TextDecoder('utf-8');
    this.chars = this.vocab.map((v) => dec.decode(v));
  }

  get vocabSize(): number {
    return this.vocab.length;
  }

  idOf(ch: string): number {
    if (ch !== '\n') throw new Error('BPETokenizer.idOf only supports the newline');
    return 10;
  }

  private encodePiece(piece: string): number[] {
    const hit = this.cache.get(piece);
    if (hit) return hit;
    let ids = Array.from(this.encoder.encode(piece));
    while (ids.length > 1) {
      let best = -1;
      for (let i = 0; i < ids.length - 1; i++) {
        const r = this.ranks.get(ids[i] * 65536 + ids[i + 1]);
        if (r !== undefined && (best < 0 || r < best)) best = r;
      }
      if (best < 0) break;
      const [a, b] = this.merges[best];
      const out: number[] = [];
      for (let i = 0; i < ids.length; i++) {
        if (i < ids.length - 1 && ids[i] === a && ids[i + 1] === b) {
          out.push(256 + best);
          i++;
        } else {
          out.push(ids[i]);
        }
      }
      ids = out;
    }
    if (this.cache.size < 50_000) this.cache.set(piece, ids);
    return ids;
  }

  encode(text: string): number[] {
    const out: number[] = [];
    for (const p of pieces(text)) for (const id of this.encodePiece(p)) out.push(id);
    return out;
  }

  bytes(ids: ArrayLike<number>): Uint8Array {
    let n = 0;
    for (let i = 0; i < ids.length; i++) n += this.vocab[ids[i]].length;
    const out = new Uint8Array(n);
    let o = 0;
    for (let i = 0; i < ids.length; i++) {
      out.set(this.vocab[ids[i]], o);
      o += this.vocab[ids[i]].length;
    }
    return out;
  }

  decode(ids: ArrayLike<number>): string {
    return new TextDecoder('utf-8').decode(this.bytes(ids));
  }
}
