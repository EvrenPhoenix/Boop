/** Shapes shared by the engine, the worker and the app. */

export interface BoopConfig {
  architecture?: 'rotary-pointer' | 'rotary-swiglu-pointer';
  vocab_size: number;
  block_size: number;
  n_layer: number;
  n_head: number;
  n_embd: number;
  dropout?: number;
  bias?: boolean;
  /** Boop-1.7 (format version 3) only. */
  ff_hidden?: number;
  pointer_width?: number;
  pointer_strength?: number;
  rope_base?: number;
  norm_eps?: number;
}

export interface TensorEntry {
  name: string;
  shape: number[];
  /** Byte offset into the weights file. */
  offset: number;
  /** Number of values. */
  length: number;
  /** Format version 3: 'int8' tensors are followed by one float32 scale per row at scaleOffset. */
  dtype?: 'float32' | 'int8';
  scaleOffset?: number;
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
  tokenizer:
    | { type: 'char' | 'word-char'; chars: string[] }
    | { type: 'byte-bpe'; version: number; pattern: string; normalisation: string; vocab_size: number; merges: [number, number][] };
  chat: { userPrefix: string; botPrefix: string; lineBreak: string; stopAtNewline: boolean };
  weights: { file: string; dtype: 'float32' | 'int8+float32'; byteOrder: 'little'; bytes: number; sha256: string; tiedOutput: string };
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

export type StopReason = 'newline' | 'length' | 'stopped' | 'end';

/** Browser format version 4 (Boop 2): sharded, checksummed weights and a chat template. */
export interface ManifestV4 {
  format_version: 4;
  model: string;
  encoding: 'f32' | 'int8' | 'int4';
  config: { vocab: number; width: number; layers: number; heads: number; head_dim: number; ffn: number; context: number; rope_theta: number; norm_eps: number };
  parameters: number;
  source_weights_sha256: string;
  tokenizer: { file: string; bytes: number; sha256: string; source_sha256: string };
  chat: {
    stop_ids: number[]; system_prompt: string; context: number; system_prompt_version?: string;
    /** The sampler settings the model was evaluated with; rep_exempt_ids are never penalised. */
    decoding?: { temperature?: number; top_k?: number; rep_penalty?: number; rep_exempt_ids?: number[] };
  };
  total_bytes: number;
  shards: { file: string; offset: number; bytes: number; sha256: string }[];
  tensors: import('./model2').Tensor2Entry[];
}

export interface ChatTurn { role: 'user' | 'assistant'; text: string }

/** Messages from the app to the engine host. */
export type HostRequest =
  | { type: 'load'; modelId: string; manifestUrl: string; backend?: 'auto' | 'webgpu' | 'wasm' }
  /** Test hook: destroy the WebGPU device to exercise the fallback. */
  | { type: 'simulate-gpu-loss' }
  | { type: 'cancel-load'; modelId: string }
  | { type: 'generate'; id: string; prompt: string; params: GenerateParams; turns?: ChatTurn[] }
  | { type: 'stop'; id: string };

/** Messages from the engine host to the app. */
export type HostEvent =
  | { type: 'progress'; modelId: string; loaded: number; total: number; phase: 'manifest' | 'weights' | 'verifying' | 'building' }
  | { type: 'ready'; modelId: string; parameters: number; fromCache: boolean; loadMs: number; stored?: boolean; backend?: string; note?: string }
  /** The GPU engine failed; the model is being rebuilt on the WebAssembly engine. */
  | { type: 'reloading'; modelId: string; message: string }
  | { type: 'error'; id?: string; modelId?: string; message: string; recoverable: boolean }
  | { type: 'token'; id: string; text: string }
  | { type: 'done'; id: string; reason: StopReason; chars: number; ms: number; prefillMs: number };
