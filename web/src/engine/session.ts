/**
 * One generation: the same algorithm as src/boop/reference.py.
 *
 * The prompt is cut to its last block_size characters and run through the
 * model. Each sampled character is fed back with the cache; when the window
 * is full, it is cut to its last `keep` characters (three quarters of the
 * block) and re-run, so positions restart from zero, as in training.
 */

import { BoopModel } from './model';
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

  /** Process the prompt. */
  start(): void {
    const ids = this.tok.encode(this.prompt);
    this.window = ids.slice(Math.max(0, ids.length - this.block));
    if (this.window.length === 0) this.window = [this.newlineId];
    this.logits = this.model.prefill(this.window);
  }

  /** Generate one character; returns it, or null when generation has finished. */
  next(): string | null {
    if (this.done) return null;
    if (!this.logits) this.start();
    if (this.output.length >= this.params.maxNewChars) return this.finish('length');
    const id = sample(this.logits!, this.params.temperature, this.params.topK, this.rng);
    if (this.params.stopAtNewline && id === this.newlineId) return this.finish('newline');
    this.output.push(id);
    this.window.push(id);
    if (this.window.length > this.block) {
      this.window = this.window.slice(this.window.length - this.keep);
      this.logits = this.model.prefill(this.window);
    } else {
      this.logits = this.model.step(id);
    }
    return this.tok.chars[id];
  }

  stop(): void {
    this.finish('stopped');
  }

  text(): string {
    return this.tok.decode(this.output);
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
