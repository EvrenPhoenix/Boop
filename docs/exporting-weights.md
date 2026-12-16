# Exporting weights for the browser

The web app does not read PyTorch files. `boop-export` converts a model's released weights into a
flat binary file and a JSON manifest:

```bash
boop-export --model boop-1                     # writes models/boop-1/browser/
boop-export --model boop-1.1                   # writes models/boop-1.1/browser/
boop-export --model boop-1 --out runs/export   # anywhere else
boop-export --model boop-1 --weights runs/my-run/final.pt --out runs/export --name my-run
```

The export is deterministic: exporting the same weights always gives byte-identical files, which
`tests/test_export.py` checks against the committed export. Values are copied exactly; nothing is
quantised or rounded.

## Format: `boop-browser-weights`, version 1

**`<name>.weights.bin`** holds every tensor of the model's state dict, in state-dict order, as
little-endian IEEE 754 float32 values in row-major (C) order, with no header and no padding. The
output layer is tied to the token embedding and is not stored twice.

**`<name>.manifest.json`**:

| Field | Meaning |
|---|---|
| `format`, `formatVersion` | `"boop-browser-weights"`, `1`. Readers must refuse versions they do not know |
| `model` | `id`, `name`, `version`, `creator`, `parameters`, `samplingDefaults` |
| `config` | Architecture: `vocab_size`, `block_size`, `n_layer`, `n_head`, `n_embd`, `dropout`, `bias` |
| `tokenizer` | `type` (`"char"`) and `chars`: the vocabulary in id order |
| `chat` | `userPrefix` (`"User: "`), `botPrefix` (`"Boop:"`), `lineBreak` (`"\n"`), `stopAtNewline` |
| `weights` | `file`, `dtype` (`"float32"`), `byteOrder` (`"little"`), `bytes`, `sha256`, `tiedOutput` (the tensor reused as the output layer) |
| `source` | The PyTorch file the export was made from, and its SHA-256 |
| `tensors` | For each tensor: `name` (state-dict key), `shape`, `offset` (in **bytes** from the start of the file) and `length` (in **values**) |

Boop-1's file is 4,146,688 bytes: exactly 1,036,672 parameters × 4 bytes.

## Compatibility

- A change that existing readers can safely ignore (a new optional field) keeps `formatVersion`.
- Anything else (another dtype, quantisation, a new architecture that needs different code)
  increases `formatVersion`. The web engine checks the version and shows a clear error instead of
  producing wrong output.
- A new architecture also needs engine support in `web/src/engine/model.ts`, plus parity fixtures
  showing it matches PyTorch ([Browser inference](browser-inference.md)).

## Format version 2

Boop-1.5 uses the same float32 layout, tied embedding and manifest fields. A v2 reader must recognise both `config.architecture = "rotary-pointer"` and `tokenizer.type = "word-char"`. The vocabulary is still in `chars` in token-id order, now including strings of several characters. Model tensors replace the learned position table with a pointer projection. Rotation tables and the causal mask are derived, so they are absent from the state dict. See the [architecture](../models/boop-1.5/architecture.md) for the exact operations.

Regenerate the new export outside the released directory with

```bash
boop-export --model boop-1.5 --out runs/export-15
python scripts/make_parity_fixtures.py --model boop-1.5 --check
```
