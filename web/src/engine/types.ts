/** Shapes shared by the engine, the worker and the app. */

export interface BoopConfig {
  architecture?: 'rotary-pointer';
  vocab_size: number;
  block_size: number;
  n_layer: number;
  n_head: number;
  n_embd: number;
  dropout?: number;
  bias?: boolean;
}

export interface TensorEntry {
  name: string;
  shape: number[];
  /** Byte offset into the weights file. */
  offset: number;
  /** Number of float32 values. */
  length: number;
}

export interface BrowserManifest {
  format: 'boop-browser-weights';
  formatVersion: number;
  model: {
    id: string;
    name: string;
    version: string;
    creator: string;
    parameters: number;
    samplingDefaults?: Partial<SamplingDefaults>;
  };
  config: BoopConfig;
  tokenizer: { type: 'char' | 'word-char'; chars: string[] };
  chat: { userPrefix: string; botPrefix: string; lineBreak: string; stopAtNewline: boolean };
  weights: { file: string; dtype: 'float32'; byteOrder: 'little'; bytes: number; sha256: string; tiedOutput: string };
  source: { file: string; sha256: string };
  tensors: TensorEntry[];
}

export interface SamplingDefaults {
  temperature: number;
  top_k: number;
  max_new_chars: number;
  memory_turns: number;
}

export interface GenerateParams {
  temperature: number;
  topK: number;
  maxNewChars: number;
  seed: number;
  stopAtNewline: boolean;
}

export type StopReason = 'newline' | 'length' | 'stopped';

/** Messages from the app to the engine host. */
export type HostRequest =
  | { type: 'load'; modelId: string; manifestUrl: string }
  | { type: 'generate'; id: string; prompt: string; params: GenerateParams }
  | { type: 'stop'; id: string };

/** Messages from the engine host to the app. */
export type HostEvent =
  | { type: 'progress'; modelId: string; loaded: number; total: number; phase: 'manifest' | 'weights' | 'verifying' | 'building' }
  | { type: 'ready'; modelId: string; parameters: number; fromCache: boolean; loadMs: number }
  | { type: 'error'; id?: string; modelId?: string; message: string; recoverable: boolean }
  | { type: 'token'; id: string; text: string }
  | { type: 'done'; id: string; reason: StopReason; chars: number; ms: number; prefillMs: number };
