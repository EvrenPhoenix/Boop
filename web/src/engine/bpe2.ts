/**
 * Boop 2 byte-level BPE, mirroring src/boop/bpe2.py (Hugging Face `tokenizers` is the reference):
 * no normalisation, the same pre-tokeniser pattern, UTF-8 bytes, merges lowest rank first, and six
 * control tokens that exist only as ids (text that looks like "<|end|>" stays ordinary bytes).
 *
 * The browser file (`<model>.tokenizer.json`, written by src/boop/export2.py) holds:
 *   byteIds[256]   id of the token for each single byte
 *   merges[n]      [left id, right id, result id] in rank order
 *   tokenBytes[]   (implied) built here by concatenation
 */

export const PAD = 0, EOT = 1, SYSTEM = 2, USER = 3, ASSISTANT = 4, END = 5;
export const N_SPECIAL = 6;

// Identical to bpe2.PATTERN (Oniguruma and JavaScript `u` mode agree on these classes).
export const PATTERN_SOURCE =
  "\\n|'(?:s|t|re|ve|m|ll|d|S|T|RE|VE|M|LL|D)(?![\\p{L}\\p{M}])| ?[\\p{L}\\p{M}]+|\\p{N}| ?[^\\s\\p{L}\\p{M}\\p{N}]+|[^\\S\\n]+(?!\\S)|[^\\S\\n]+";

export interface Bpe2File {
  format: 'boop-bpe2';
  vocab_size: number;
  sha256: string;
  byte_ids: number[];
  merges: [number, number, number][];
  specials: string[];
  pattern: string;
  system_prompt: string;
}

export class Bpe2Tokenizer {
  readonly vocabSize: number;
  readonly tokenBytes: Uint8Array[];
  readonly systemPrompt: string;
  private readonly rank = new Map<number, number>();
  private readonly result: Int32Array;
  private readonly left: Int32Array;
  private readonly right: Int32Array;
  private readonly byteIds: Int32Array;
  private readonly re: RegExp;
  private readonly cache = new Map<string, number[]>();
  private readonly enc = new TextEncoder();

  constructor(f: Bpe2File) {
    if (f.format !== 'boop-bpe2') throw new Error('not a Boop 2 tokeniser file');
    if (f.pattern !== PATTERN_SOURCE) throw new Error('tokeniser pattern mismatch');
    this.vocabSize = f.vocab_size;
    this.systemPrompt = f.system_prompt;
    this.re = new RegExp(PATTERN_SOURCE, 'gu');
    this.byteIds = Int32Array.from(f.byte_ids);
    const n = f.merges.length;
    this.left = new Int32Array(n);
    this.right = new Int32Array(n);
    this.result = new Int32Array(n);
    this.tokenBytes = new Array(f.vocab_size).fill(null).map(() => new Uint8Array(0));
    f.byte_ids.forEach((id, b) => { this.tokenBytes[id] = new Uint8Array([b]); });
    f.merges.forEach(([a, b, r], i) => {
      this.left[i] = a; this.right[i] = b; this.result[i] = r;
      this.rank.set(a * 65536 + b, i);
      const x = this.tokenBytes[a], y = this.tokenBytes[b];
      const v = new Uint8Array(x.length + y.length);
      v.set(x); v.set(y, x.length);
      this.tokenBytes[r] = v;
    });
  }

  pieces(text: string): string[] {
    return text.match(this.re) ?? [];
  }

  private encodePiece(piece: string): number[] {
    const hit = this.cache.get(piece);
    if (hit) return hit;
    const bytes = this.enc.encode(piece);
    let ids: number[] = Array.from(bytes, (b) => this.byteIds[b]);
    while (ids.length > 1) {
      let best = -1, at = -1;
      for (let i = 0; i < ids.length - 1; i++) {
        const r = this.rank.get(ids[i] * 65536 + ids[i + 1]);
        if (r !== undefined && (best < 0 || r < best)) { best = r; at = i; }
      }
      if (best < 0) break;
      const a = this.left[best], b = this.right[best], res = this.result[best];
      const out: number[] = [];
      for (let i = 0; i < ids.length; i++) {
        if (i >= at && i < ids.length - 1 && ids[i] === a && ids[i + 1] === b) { out.push(res); i++; } else out.push(ids[i]);
      }
      ids = out;
    }
    if (this.cache.size < 50_000) this.cache.set(piece, ids);
    return ids;
  }

  /** Ordinary text: never produces control tokens. */
  encode(text: string): number[] {
    const out: number[] = [];
    for (const p of this.pieces(text)) for (const id of this.encodePiece(p)) out.push(id);
    return out;
  }

  /** <|system|>S<|end|> then <|user|>U<|end|><|assistant|>A<|end|>... then <|assistant|>. */
  chat(turns: { role: 'user' | 'assistant'; text: string }[], system: string | null = this.systemPrompt): number[] {
    const ids: number[] = [];
    if (system !== null) ids.push(SYSTEM, ...this.encode(system), END);
    for (const t of turns) ids.push(t.role === 'user' ? USER : ASSISTANT, ...this.encode(t.text), END);
    ids.push(ASSISTANT);
    return ids;
  }

  bytes(ids: ArrayLike<number>): Uint8Array {
    let n = 0;
    for (let i = 0; i < ids.length; i++) n += ids[i] < N_SPECIAL ? 0 : this.tokenBytes[ids[i]].length;
    const out = new Uint8Array(n);
    let o = 0;
    for (let i = 0; i < ids.length; i++) {
      if (ids[i] < N_SPECIAL) continue;
      out.set(this.tokenBytes[ids[i]], o);
      o += this.tokenBytes[ids[i]].length;
    }
    return out;
  }

  decode(ids: ArrayLike<number>): string {
    return new TextDecoder('utf-8').decode(this.bytes(ids));
  }
}
