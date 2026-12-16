/**
 * Character and hybrid tokenisers, identical to src/boop/tokeniser.py:
 * typographic quotes and dashes become ASCII, anything outside the
 * vocabulary becomes '?'.
 */

const NORMALISE: Record<string, string> = {
  '‘': "'",
  '’': "'",
  '“': '"',
  '”': '"',
  '–': '-',
  '—': '-',
};

export class CharTokenizer {
  readonly chars: string[];
  private readonly stoi: Map<string, number>;
  private readonly unkId: number;

  constructor(chars: string[], private readonly type: 'char' | 'word-char' = 'char') {
    this.chars = chars;
    this.stoi = new Map(chars.map((c, i) => [c, i]));
    const unk = this.stoi.get('?');
    if (unk === undefined) throw new Error("Tokeniser vocabulary must contain '?'");
    this.unkId = unk;
  }

  get vocabSize(): number {
    return this.chars.length;
  }

  idOf(ch: string): number {
    const id = this.stoi.get(ch);
    if (id === undefined) throw new Error(`Character ${JSON.stringify(ch)} is not in the vocabulary`);
    return id;
  }

  encode(text: string): number[] {
    const ids: number[] = [];
    if (this.type === 'word-char') {
      // Match Python's case-sensitive word boundaries before ASCII fallback.
      for (const [piece] of text.matchAll(/ ?[A-Za-z]+|./gsu)) {
        const id = this.stoi.get(piece);
        if (id !== undefined) ids.push(id);
        else for (const ch of piece) ids.push(this.stoi.get(NORMALISE[ch] ?? ch) ?? this.unkId);
      }
      return ids;
    }
    // for..of walks Unicode code points, like iterating a Python str
    for (const raw of text) {
      const ch = NORMALISE[raw] ?? raw;
      ids.push(this.stoi.get(ch) ?? this.unkId);
    }
    return ids;
  }

  decode(ids: ArrayLike<number>): string {
    let s = '';
    for (let i = 0; i < ids.length; i++) s += this.chars[ids[i]];
    return s;
  }
}
