/**
 * One generation: the same algorithm as src/boop/reference.py.
 *
 * The prompt is cut to its last block_size tokens and run through the
 * model. Each sampled token is fed back with the cache; when the window
 * is full, it is cut to its last `keep` tokens (three quarters of the
 * block) and re-run, so positions restart from zero, as in training.
 */

import { BoopModel, PREFILL_CHUNK } from './model';
import { Mulberry32, sample } from './sampler';
import { CharTokenizer } from './tokenizer';
import type { GenerateParams, StopReason } from './types';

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
  reason: StopReason | null = null;

  constructor(
    private readonly model: BoopModel,
    private readonly tok: CharTokenizer,
    private readonly prompt: string,
    private readonly params: GenerateParams,
  ) {
    this.rng = new Mulberry32(params.seed);
    this.block = model.config.block_size;
    this.keep = Math.floor((this.block * 3) / 4);
    this.newlineId = tok.idOf('\n');
  }

  /** Incremental prefill lets the worker process Stop during a long prompt. */
  *prefill(): Generator<void> {
    if (this.window.length === 0) {
      const ids = this.tok.encode(this.prompt);
      this.window = ids.length ? ids.slice(-this.block) : [this.newlineId];
    }
    this.model.reset();
    // Chunks give the same logits as one token at a time (see BoopModel.extend), several times faster.
    for (let i = 0; i < this.window.length; i += PREFILL_CHUNK) {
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
    const piece = this.tok.chars[id].slice(0, this.params.maxNewChars - this.chars);
    this.chars += piece.length;
    return piece;
  }

  stop(): void {
    this.finish('stopped');
  }

  text(): string {
    return this.tok.decode(this.output).slice(0, this.chars);
  }

  private finish(reason: StopReason): null {
    this.done = true;
    this.reason = reason;
    return null;
  }
}

/** Run a whole generation synchronously (tests and tools). */
export function generateText(model: BoopModel, tok: CharTokenizer, prompt: string, params: GenerateParams): string {
  const s = new GenerationSession(model, tok, prompt, params);
  s.start();
  while (s.next() !== null) { /* keep going */ }
  return s.text();
}
