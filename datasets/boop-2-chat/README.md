# Boop 2 conversation data

The builders for Boop 2's fine-tuning data. No conversation text is kept in git.

| File | What it is |
|---|---|
| `build_chat.py` | Builds and screens a training set from public data sets and generated conversations |
| `gen_open.py`, `gen_vllm.py`, `gen_tpu.py` | Write conversations with an openly licensed model on free CPU, GPU or TPU |
| `boop_classic.py`, `boop_voice.py` | Deterministic generators for Boop's own way of talking |
| `owner_material.py`, `OWNER_TEMPLATE.md` | Reads material written by the owner; none was supplied for 2.0.0 |
| `sources.json` | Each public source, its licence and the evidence for it |
| `build-summary-*.json` | Counts and checksums of each build, named after the experiment. **c16** was used for the release; `build-summary.json` is the first build |
