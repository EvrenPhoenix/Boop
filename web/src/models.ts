/** An entry in models/registry.json, as written by scripts/sync-models.mjs. */
export interface ModelEntry {
  id: string;
  name: string;
  generation: number;
  version: string;
  parameters: number;
  summary: string;
  default: boolean;
  manifest: string;
  weightsBytes: number;
  /** Browser format version; 4 = Boop 2 (chat turns, sharded download). */
  format?: number;
  candidate?: boolean;
  samplingDefaults: { temperature: number; top_k: number; max_new_chars: number; memory_turns: number };
  limitations: string[];
  links: { modelCard: string; release: string };
}

export const megabytes = (b: number) => `${(b / 1e6).toFixed(b < 1e7 ? 1 : 0)} MB`;

/** Downloads above this size are asked about first. */
export const LARGE_DOWNLOAD = 20e6;
