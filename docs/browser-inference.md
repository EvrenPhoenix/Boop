# Browser inference

The Boop web app runs models **entirely on your device**. The page downloads the model's weights
once (about 4 MB for Boop-1), checks them against the SHA-256 checksum in the manifest, keeps them in
the browser's Cache Storage, and generates text locally. No conversation is sent anywhere.

## The engine

`web/src/engine/` is a small TypeScript implementation of Boop's transformer:

| File | Role |
|---|---|
| `tokenizer.ts` | Character tokeniser with the same normalisation as Python (curly quotes and dashes to ASCII, unknown characters to `?`) |
| `model.ts` | The transformer: LayerNorm (eps 1e-5), causal self-attention, exact (erf) GELU, tied output layer, with a **key/value cache** |
| `sampler.ts` | Seeded sampling: mulberry32 random numbers, top-k, temperature, inverse-CDF draw; temperature 0 is greedy |
| `session.ts` | Generation with Boop's context-window rule |
| `host.ts` | Download with progress, checksum, caching, generation loop with streaming and stop |
| `worker.ts`, `client.ts` | Runs the host in a Web Worker, or on the main thread if workers are unavailable |

The context-window rule is shared exactly with the Python reference (`src/boop/reference.py`):
the prompt is cut to its last 256 characters; when generation fills the window, the window is cut to
its last 192 characters (three quarters) and re-read, so positions restart at 0.

## Why not ONNX Runtime Web?

ONNX Runtime Web was evaluated first. A plain ONNX export of Boop has no key/value cache, so every
new character would recompute the full 256-character window, and the runtime's WebAssembly files
are larger than the model itself. Measured in Chromium on the training machine
([benchmark](../benchmarks/README.md)):

| | Boop engine with cache | Full-window recompute (estimate) |
|---|---|---|
| Time per new character | 2.3 ms | about 580 ms |
| Characters a second | about 430 | about 1.7 |

A SIMD-optimised runtime would do the recompute faster, but it would still do about 250 times more
arithmetic per character. For a model this size, a small purpose-built engine is faster, lighter and
easier to audit. A future, larger generation may justify revisiting this (for example WebGPU).

### Boop 2 engine (format 4): WebAssembly SIMD and WebGPU

Format 4 (Boop 2) adds sharded, checksummed int8 and int4 weights and two back-ends in the same Web
Worker. WebAssembly SIMD is the default everywhere. WebGPU is feature-detected: it is used only when the
browser offers a hardware adapter (software adapters are refused). The engine runs a self-check at load,
and the first 8 decode steps must reach 12 tokens a second; otherwise Boop falls back to WebAssembly. If
the GPU device is lost during a conversation, the model is rebuilt on WebAssembly and the user is told.
`?backend=wasm` or `?backend=webgpu` forces a back-end for testing. Formats 1 to 3 (Boop 1.x) are
unchanged and never use WebGPU.

Verified: WebGPU logits match PyTorch (relative difference under 1e-4, identical greedy tokens) for int8
and int4 on Chromium's software adapter (SwiftShader), and the GPU-loss fallback works in a real worker
(`web/e2e/gpu.spec.ts`). **Not yet measured: WebGPU speed on a real GPU**, and any mobile device.
Software-adapter speeds are not indicative of real hardware.

## Numerical parity with PyTorch

`scripts/make_parity_fixtures.py` runs the PyTorch model and the Python reference sampler on five cases
(a normal question, a multi-turn joke, a prompt longer than the window, Unicode normalisation, and
420 characters of free-running generation through the window shift) and saves the expected
results in `web/tests/fixtures/<model>-parity.json`, one file per model (`boop-1`, `boop-1.1`).
`npm test` checks the browser engine against every one of them:

| Check | Result |
|---|---|
| Final-position logits | agree within 1e-4 for all five cases |
| Greedy generation | identical, character for character |
| Seeded sampling (seeds 1 and 42 at T 0.7, top-k 15; seed 2026 at T 1.0, no top-k) | identical, character for character |
| mulberry32 random numbers | bit-for-bit identical |
| Weights | checksum matches the manifest; 1,036,672 parameters |

`tests/test_inference.py` checks the same fixtures from the Python side, and that the reference
sampler agrees with PyTorch's own greedy generation. The browser tests (`npm run test:e2e`) also
confirm that a greedy reply in the running app equals the PyTorch reference.

Seeded sampling matches because both sides use the same random-number generator and the same
sampling arithmetic, and the logit differences (about 1e-6) are far smaller than the gaps between
choices. In principle a near-tie could resolve differently; none occurs in the fixtures.

## Memory and devices

Boop-1 needs about 4 MB for its weights and about 1.3 MB for the key/value cache. Generation runs in a Web Worker so
the page stays responsive, and yields regularly so that *Stop* takes effect at once. The app has
been tested in Chromium on desktop and on an emulated Pixel 7 screen; other browsers and real phones
have not yet been tested systematically.

## Boop-1.5

For version 2 the engine rotates query/key pairs, caches the rotated keys and keeps a separate cache of pointer keys and token ids. It retains the last 512 **tokens** and re-reads the last 384 on overflow. Temperature and top-k act on tokens. The displayed response length and length slider still count characters, including when a token would cross the limit. A 512-token window is an upper bound on visible input, with shorter histories selected by the memory setting.

The same worker streams text, verifies fresh and cached weights and yields while reading long prompts. Each model uses its own manifest, SHA-256 and cache key. Older tokenisers, weights and context sizes remain intact. See the [Boop-1.5 architecture](../models/boop-1.5/architecture.md) and [three-model comparison](../evaluations/boop-1.5/README.md).

## Boop-1.6 and chunked prompt reading

Boop-1.6 uses the version 2 engine unchanged, with its own weights, manifest and checksum.

From this release the engine reads the prompt in chunks of 32 tokens (`PREFILL_CHUNK` in `model.ts`). For every model, each chunk goes through each layer as one batch. Each weight row is used for all the chunk's tokens at once, instead of once per token. Logits come only from the last position. The pointer keys and the key/value cache are filled for every position.

The arithmetic for each position is the same as before, in the same order, so the result is bit-identical to reading one token at a time. `web/tests/engine.test.ts` checks this for every model's fixture with chunks of 2, 7, 32 and 150 tokens, comparing the logits and the cache exactly. The worker still yields between chunks, so *Stop* still takes effect quickly.

In headless Chromium on a four-core cloud CPU, a full 512-token window took 4.2 s instead of 7.5 s ([Boop-1.6 evaluation](../evaluations/boop-1.6/README.md#inference-performance)). Cached generation is unchanged at about 70 tokens a second.

## Boop-1.7: format 3, byte-level tokens and 8-bit weights

Boop-1.7 needs version 3 of the manifest and engine ([model17.ts](../web/src/engine/model17.ts), [bpe.ts](../web/src/engine/bpe.ts)); versions 1 and 2 are unchanged.

- **Architecture `rotary-swiglu-pointer`.**
  - RMSNorm, SwiGLU feed-forward layers and no biases.
  - Rotary attention with five 64-dimensional heads.
  - The same pointer (copy) head as Boop-1.5, with its own key cache.
- **Byte-level BPE tokens.**
  - The tokeniser applies the same normalisation, pre-tokenisation and merges as the Python one.
  - Decoding streams UTF-8, so a character split across tokens appears only when it is complete.
  - Length limits count Unicode code points, as Python does.
- **8-bit weights.**
  - A manifest may store a matrix as int8 with one float32 scale per row (`dtype`, `scaleOffset`).
  - The engine turns these into 32-bit values once, when the model loads, so inference arithmetic is unchanged.
  - Small float32 tensors in an 8-bit file are copied too, so the downloaded buffer can be freed.
  - The parity fixtures check the 8-bit download against PyTorch with the same rounding.
- **Prompt reading.** The batched kernel works on four tokens and four rows at a time in the same summation order, so results stay bit-identical.
- **Cache reuse.** Between turns, the engine keeps the longest cached prefix of the new prompt (never the whole window) and reads only the rest.

In headless Chromium on a four-core cloud CPU, Boop-1.7 reads a full 512-token window in about 5 s and generates at 79–97 tokens a second. Its download is 11.1 MB (43.8 MB in 32-bit floats). See the [Boop-1.7 evaluation](../evaluations/boop-1.7/README.md#browser-performance).
