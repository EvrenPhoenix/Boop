/**
 * One generation: the same algorithm as src/boop/reference.py.
 *
 * The prompt is cut to its last block_size tokens and run through the
 * model. Each sampled token is fed back with the cache; when the window
 * is full, it is cut to its last `keep` tokens (three quarters of the
 * block) and re-run, so positions restart from zero, as in training.
 */

import { PREFILL_CHUNK } from './model';
import { Mulberry32, sample } from './sampler';
import type { BoopConfig, GenerateParams, StopReason } from './types';

/** What a session needs from a model: BoopModel (versions 1 and 2) and SwiGLUModel (version 3). */
export interface SessionModel {
  readonly config: BoopConfig;
  reset(): void;
  /** Optional: keep the cached prefix shared with `ids`, return its length (SwiGLUModel). */
  reuse?(ids: number[]): number;
  extend(ids: number[]): Float32Array;
  step(id: number): Float32Array;
}

/** What a session needs from a tokeniser: CharTokenizer or BPETokenizer. */
export interface SessionTokenizer {
  readonly chars: string[];
  /** Byte-level tokenisers hold UTF-8 bytes per token; their text is streamed through a decoder. */
  readonly vocab?: Uint8Array[];
  encode(text: string): number[];
  decode(ids: ArrayLike<number>): string;
  idOf(ch: string): number;
}

/** Length in code points, as Python's len() counts. */
function codePoints(s: string): number {
  let n = 0;
  for (const _ of s) n++;
  return n;
}

function firstCodePoints(s: string, n: number): string {
  if (n <= 0) return '';
  let i = 0;
  for (const ch of s) {
    if (n-- === 0) break;
    i += ch.length;
  }
  return s.slice(0, i);
}

export class GenerationSession {
  private readonly rng: Mulberry32;
  private readonly block: number;
  private readonly keep: number;
  private readonly newlineId: number;
  private window: number[] = [];
  private logits: Float32Array | null = null;
  readonly output: number[] = [];
  chars = 0;
  done = false;
  /** Byte-level models only: streaming decoder and code points of text already returned. */
  private readonly decoder: TextDecoder | null;
  private emitted = 0;
  reason: StopReason | null = null;

  constructor(
    private readonly model: SessionModel,
    private readonly tok: SessionTokenizer,
    private readonly prompt: string,
    private readonly params: GenerateParams,
  ) {
    this.rng = new Mulberry32(params.seed);
    this.block = model.config.block_size;
    this.keep = Math.floor((this.block * 3) / 4);
    this.newlineId = tok.idOf('\n');
    this.decoder = tok.vocab ? new TextDecoder('utf-8') : null;
  }

  /** Incremental prefill lets the worker process Stop during a long prompt. */
  *prefill(): Generator<void> {
    if (this.window.length === 0) {
      const ids = this.tok.encode(this.prompt);
      this.window = ids.length ? ids.slice(-this.block) : [this.newlineId];
    }
    // A model that can reuse its cache only runs the tokens after the part it already holds (the
    // conversation so far); the logits are identical to a full prefill.
    const start = this.model.reuse ? this.model.reuse(this.window) : (this.model.reset(), 0);
    // Chunks give the same logits as one token at a time (see BoopModel.extend), several times faster.
    for (let i = start; i < this.window.length; i += PREFILL_CHUNK) {
      this.logits = this.model.extend(this.window.slice(i, i + PREFILL_CHUNK));
      yield;
    }
  }

  get needsPrefill(): boolean {
    return this.logits === null && this.chars < this.params.maxNewChars;
  }

  start(): void {
    for (const _ of this.prefill()) { /* synchronous reference path */ }
  }

  /** Generate one token; returns it, or null when generation has finished. */
  next(): string | null {
    if (this.done) return null;
    if (this.chars >= this.params.maxNewChars) return this.finish('length');
    if (!this.logits) this.start();
    const id = sample(this.logits!, this.params.temperature, this.params.topK, this.rng);
    if (this.params.stopAtNewline && id === this.newlineId) return this.finish('newline');
    this.output.push(id);
    this.window.push(id);
    if (this.window.length > this.block) {
      this.window = this.window.slice(this.window.length - this.keep);
      this.logits = null; // re-read incrementally before the next sampling step
    } else {
      this.logits = this.model.step(id);
    }
    if (this.decoder) {
      // As src/boop/reference.py: the length limit counts each token's own decoded text in code
      // points; the text returned is whole characters, so a character split across tokens appears
      // once its last byte arrives.
      this.chars += codePoints(this.tok.chars[id]);
      const text = this.decoder.decode(this.tok.vocab![id], { stream: true });
      const piece = firstCodePoints(text, this.params.maxNewChars - this.emitted);
      this.emitted += codePoints(piece);
      return piece;
    }
    const piece = this.tok.chars[id].slice(0, this.params.maxNewChars - this.chars);
    this.chars += piece.length;
    return piece;
  }

  stop(): void {
    this.finish('stopped');
  }

  text(): string {
    if (this.decoder) return firstCodePoints(this.tok.decode(this.output), this.params.maxNewChars);
    return this.tok.decode(this.output).slice(0, this.chars);
  }

  private finish(reason: StopReason): null {
    this.done = true;
    this.reason = reason;
    return null;
  }
}

/** Run a whole generation synchronously (tests and tools). */
export function generateText(model: SessionModel, tok: SessionTokenizer, prompt: string, params: GenerateParams): string {
  const s = new GenerationSession(model, tok, prompt, params);
  s.start();
  while (s.next() !== null) { /* keep going */ }
  return s.text();
}
