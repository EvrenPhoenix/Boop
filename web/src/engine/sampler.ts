/**
 * Seeded sampling, identical to src/boop/reference.py, so that a given seed
 * produces the same text in Python and in the browser.
 */

/** mulberry32: a tiny 32-bit PRNG returning floats in [0, 1). */
export class Mulberry32 {
  private state: number;

  constructor(seed: number) {
    this.state = seed >>> 0;
  }

  next(): number {
    this.state = (this.state + 0x6d2b79f5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ (t + Math.imul(t ^ (t >>> 7), t | 61))) >>> 0;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
}

/**
 * Pick the next id: greedy when temperature <= 0; otherwise keep the top-k
 * logits (ties broken by lower id), apply temperature, softmax, and draw once.
 */
export function sample(logits: ArrayLike<number>, temperature: number, topK: number, rng: Mulberry32): number {
  const n = logits.length;
  if (temperature <= 0) {
    let best = 0;
    for (let i = 1; i < n; i++) if (logits[i] > logits[best]) best = i;
    return best;
  }
  const order = Array.from({ length: n }, (_, i) => i);
  order.sort((a, b) => (logits[b] - logits[a]) || (a - b));
  const k = !topK || topK <= 0 ? n : Math.min(topK, n);
  const kept = order.slice(0, k);
  const scaled = kept.map((i) => logits[i] / temperature);
  const m = Math.max(...scaled);
  const weights = scaled.map((s) => Math.exp(s - m));
  let total = 0;
  for (const w of weights) total += w;
  const u = rng.next() * total;
  let acc = 0;
  for (let j = 0; j < k; j++) {
    acc += weights[j];
    if (u < acc) return kept[j];
  }
  return kept[k - 1];
}

/** A fresh random seed for everyday chatting. */
export function randomSeed(): number {
  if (typeof crypto !== 'undefined' && crypto.getRandomValues) {
    return crypto.getRandomValues(new Uint32Array(1))[0];
  }
  return Math.floor(Math.random() * 4294967296) >>> 0;
}
