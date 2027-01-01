<p align="center">
</p>

<h1 align="center">Boop</h1>

<p align="center">
  <strong>Language models, conversational intelligence and creative AI experiences, built in the open.</strong><br>
  <a href="https://evrenphoenix.github.io/Boop/">Chat with Boop</a> ·
  <a href="models/boop-2.1/model-card.md">Boop 2.1 model card</a> ·
  <a href="https://github.com/EvrenPhoenix/Boop/releases">Releases</a> ·
  <a href="docs/README.md">Documentation</a>
</p>

<p align="center">
  <a href="https://github.com/EvrenPhoenix/Boop/actions/workflows/ci.yml"><img src="https://github.com/EvrenPhoenix/Boop/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/EvrenPhoenix/Boop/actions/workflows/pages.yml"><img src="https://github.com/EvrenPhoenix/Boop/actions/workflows/pages.yml/badge.svg" alt="Pages deployment status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-Proprietary-8b5cf6" alt="Proprietary licence"></a>
</p>

> **Proprietary software — All rights reserved**  
> You may view and study Boop here. Reuse of new code, documentation, datasets and model weights requires written permission unless applicable law, GitHub’s terms or another licence permits it. See the [full terms](LICENSE).  
> For licensing and partnerships, contact [Evren Phoenix](https://github.com/EvrenPhoenix).

Boop is an independent artificial intelligence project by Evren Phoenix, dedicated to advancing language models, conversational intelligence and creative AI experiences through research, experimentation and continuous innovation.

Every Boop model is trained by the project itself, either from scratch (Boop-1, Boop-1.5, Boop-1.7 and Boop 2) or, like Boop-1.1 and Boop-1.6, from an earlier Boop. Each is published with its weights, data, training code and evaluation, and runs entirely on your own device.

<p align="center">
  <img src="docs/assets/screenshots/desktop-light.png" width="72%" alt="The Boop web app on a desktop, light theme, with a short conversation">
  <img src="docs/assets/screenshots/mobile-dark.png" width="21%" alt="The Boop web app on a phone, dark theme">
</p>

## Vision

Boop explores how far careful design can take language models, from the very small upwards. Each
generation is a complete, reproducible experiment: what was built, how it was trained, how it was
measured and what it could and could not do. The project values:

- **Openness.** Weights, datasets, training scripts, logs and evaluations are published together.
- **Honesty.** Results are measured, not claimed. Every model card lists what the model gets wrong.
- **Privacy.** Boop runs locally. The web app sends nothing you type to any server.
- **Craft.** A distinct personality and a carefully made experience, not an imitation of anyone else's.

## Model generations

| Model | Released | Parameters | Context | Status | Links |
|---|---|---|---|---|---|
| **Boop 2.1** (default) | January 2027 | 100,682,496 | 1,024 tokens | Available | [Model card](models/boop-2.1/model-card.md) · [Files](models/boop-2.1/README.md) · [Release `boop-2-v2.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.1.0) |
| **Boop 2** | December 2026 | 100,682,496 | 1,024 tokens | Available | [Model card](models/boop-2/model-card.md) · [Files](models/boop-2/README.md) · [Release `boop-2-v2.0.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.0.0) |
| **Boop-1.7** | December 2026 | 10,942,209 | 512 tokens | Available | [Model card](models/boop-1.7/model-card.md) · [Files](models/boop-1.7/README.md) · [Release `boop-1-v1.7.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.7.0) |
| **Boop-1.6** | December 2026 | 5,034,369 | 512 tokens | Available | [Model card](models/boop-1.6/model-card.md) · [Files](models/boop-1.6/README.md) · [Release `boop-1-v1.6.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.6.0) |
| **Boop-1.5** | December 2026 | 5,034,369 | 512 tokens | Available | [Model card](models/boop-1.5/model-card.md) · [Files](models/boop-1.5/README.md) · [Release `boop-1-v1.5.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.5.0) |
| **Boop-1.1** | December 2026 | 1,036,672 | 256 characters | Available | [Model card](models/boop-1.1/model-card.md) · [Files](models/boop-1.1/README.md) · [Release `boop-1-v1.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.1.0) |
| **Boop-1** | December 2026 | 1,036,672 | 256 characters | Available | [Model card](models/boop-1/model-card.md) · [Files](models/boop-1/README.md) · [Release `boop-1-v1.0.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.0.0) |

Boop 2 is the first of the second generation: about ten times the size of Boop-1.7, trained from scratch on openly licensed and educational text and then on conversations. On [144 unseen probes](evaluations/boop-2/README.md), with the same seeds for every model, 74.2% of its sampled replies passed, against 54.1% for Boop-1.7. It is much better at sums, facts, corrections and remembering what you said. It can still be confidently wrong, is poor at following detailed instructions and can misread a feeling. It is a 101 MB download; Boop-1.7 is the best choice where that is too much.

[Boop 2.1](models/boop-2.1/model-card.md) is Boop 2 trained further from the 2.0.0 weights, and is now the default. On 55 held-out chat probes it passed 68.7%, against 63.5% for 2.0.0 and 34.0% for GPT-1. The gain over 2.0.0 is within chance on a set that size, and it is worse at taking in a correction. Against GPT-1 it is also ahead on two public language tests, level on three and far behind on one (LAMBADA).

Boop-1.7 is a new model with twice Boop-1.6's parameters and its own byte-level tokeniser, trained from scratch on public-domain books and 400,000 new synthetic conversations. It trained for 10 h 15 min on two machines at once: this project's four-core CPU and a Camber node within its free allowance. On a [225-probe comparison](evaluations/boop-1.7/README.md) with the same seeds for every model, 72.7% of its sampled replies passed, against 53.3% for Boop-1.6. It is much better at sums worded like its training data, at remembering what you said earlier and at noticing feelings. Naturally worded sums are still usually wrong, it knows few facts, and it is the least playful Boop so far. Every earlier model is still in the selector.

Boop-1.6 is Boop-1.5 trained further, for 1 h 51 min on a four-core CPU, on 104,000 new synthetic conversations about who is who, remembering details, feelings, negation, reasoning and admitting what it doesn't know. On a [154-probe comparison](evaluations/boop-1.6/README.md) with the same seeds for every model, 70.5% of its sampled replies passed. Boop-1.5 passed 32.9% and Boop-1.1 37.7%. Asked "So who am I?" after "I'm Boop, not you.", it now answers "You're Boop! We have the same name." Its arithmetic is still wrong, it can take "I'm furious" for a name, and it is less playful than Boop-1.1.

Boop-1.5 was trained from scratch with rotary attention, a learned copy mechanism and a hybrid word/character tokeniser. On a [new 71-prompt comparison](evaluations/boop-1.5/README.md), 58.2% of sampled replies passed, up from 30.5% for Boop-1.1. It copies unfamiliar numbers and names more accurately and responds more appropriately to many everyday messages. It still struggles with arithmetic and surprising turns of phrase. Boop-1.1 stayed the default at the time because identity accuracy and variety fell.

Boop-1 is a character-level, GPT-style transformer trained in 90.6 minutes on a 4-core CPU.
It has a stable identity and a cute, playful voice, and it is a deliberately small first step:
it cannot copy names or numbers from a conversation, and its arithmetic is unreliable.

Boop-1.1 is Boop-1 trained for a further 150 minutes on new synthetic dialogue, with the same size
and personality. On held-out prompts it is clearly better:
- it copies and remembers names and numbers (0% → 65%);
- it notices feelings (11% → 32%);
- it follows up (7% → 27%);
- it repeats itself less.

Its arithmetic is still wrong, and it is worse than Boop-1 at saying its own name when asked in an
unfamiliar way. See the [evaluation](evaluations/boop-1.1/README.md) for both sides. Boop-1 is
unchanged and can still be chosen in the web app.

Future generations live alongside it in [`models/`](models/registry.json); the web app and the Python
tools pick them up from the registry. See [Adding a new model generation](docs/training-new-models.md).

## Quick start

### In your browser

Open **<https://evrenphoenix.github.io/Boop/>**. The selected model (101 MB for Boop 2, after asking first; about 4 to 11 MB for earlier Boops) downloads once, is checked
against its SHA-256 checksum and then runs on your device in a Web Worker. Conversations are saved
only in your browser's local storage, and you can delete them at any time.

### In Python

```bash
git clone https://github.com/EvrenPhoenix/Boop.git
cd Boop
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # or any PyTorch 2.1+ build
pip install -e .

python scripts/download_assets.py boop-2.1  # Boop 2.1's weights (403 MB); not needed for earlier Boops
boop-chat                                   # chat with the default model, Boop 2.1 (/reset, /temp 0.5, /quit)
boop-chat --model boop-1                    # or with Boop-1
boop-chat --model boop-1.5                  # or any other generation
boop-generate --message "who made you?" --samples 3
```

`python -m boop.chat` and `python -m boop.generate` work too. Everything runs offline.

### Run the web app locally

```bash
cd web
npm ci
npm run dev        # http://localhost:5173
```

## Downloads

Released files are attached to each model's GitHub release and verified by `SHA256SUMS.txt`.
[Boop 2.1](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.1.0) includes float32 PyTorch weights, 8-bit browser weights and the evaluation results with every reply.
[Boop 2](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.0.0) includes float32 PyTorch weights, 8-bit browser weights and the evaluation with every reply.
[Boop-1.7](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.7.0) includes float32 PyTorch weights, 8-bit browser weights, the complete training state at the end of training (two files), dataset v6 with the focus and names sets and the book text, the five-model evaluation with every reply, both machines' training logs and the loss plot.
[Boop-1.6](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.6.0) includes float32 PyTorch and browser weights, the resumable checkpoint at the released step, dataset v5, the full four-model evaluation with every reply, training logs and the loss graph.
[Boop-1.5](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.5.0) includes float32 PyTorch and browser weights, a resumable checkpoint, v4 data and generators, evaluation, training logs and loss graph.

Boop-1.1's release, [`boop-1-v1.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.1.0),
holds:
- `boop-1.1.pt`;
- its browser export, tokeniser and configuration;
- `boop-1.1-checkpoint-step11999.pt`;
- `boop-1.1-datasets.zip` and `boop-1.1-evaluation.zip`;
- its loss graph.

Boop-1's release holds:

| File | What it is |
|---|---|
| `boop-1.pt` | Boop-1's final trained weights (also in this repository at [`models/boop-1/boop-1.pt`](models/boop-1/boop-1.pt)) |
| `boop-1.weights.bin`, `boop-1.manifest.json` | The same weights exported for the browser |
| `boop-1-phase1.pt` | Weights at the end of training phase 1 |
| `boop-1-checkpoint-step7499.pt` | The full, resumable training state |
| `boop-1-datasets.zip` | Both dataset versions with their splits and generation scripts |
| `boop-1-evaluation.zip`, `boop-1-training-loss.png` | Evaluation reports and the loss graph |
| `boop-1-original-project.zip` | The complete original project, exactly as trained |

To fetch the large files into a clone, with checksum verification:

```bash
python scripts/download_assets.py            # Boop-1's .pt files
python scripts/download_assets.py boop-1.7 --all
python scripts/download_assets.py boop-1.6 --all
python scripts/download_assets.py boop-1.5 --all
python scripts/download_assets.py boop-1.1   # Boop-1.1's .pt files
python scripts/download_assets.py --all      # every Boop-1 file
```

## Repository structure

```
Boop/
├── models/              one folder per model generation, plus registry.json
│   ├── boop-1/          weights, config, tokeniser, model card, browser export
│   ├── boop-1.5/        rotary decoder, word/character tokeniser and browser v2 export
│   ├── boop-1.6/        Boop-1.5's architecture, trained further
│   ├── boop-1.7/        SwiGLU decoder, byte-level BPE tokeniser and 8-bit browser v3 export
│   ├── boop-1.1/        the same for Boop-1.1
│   └── boop-2*/         Boop 2.0 and 2.1: 100M-parameter decoder, 20,480-entry BPE and int8 browser export
├── src/boop/            Python package: architecture, tokeniser, inference, export, chat
├── configs/             model recipes (models/) and hardware settings (gpu/, tpu/) for the shared trainer
├── training/            common/, gpu/, tpu/: the shared trainer (Boop 2 onwards); kaggle/: session tooling;
│                        boop-1*/: each 1.x model's own training scripts, logs and recipes
├── notebooks/           the GPU (T4 x2) and TPU (v5e-8) trainer notebooks, inert unless told to train
├── datasets/            boop-1/ (v1, v2), boop-1.1/ (v3), boop-1.5/ (v4), boop-1.6/ (v5) and boop-1.7/ (v6, books)
├── evaluations/         one folder per model with evaluation scripts and published results
├── benchmarks/          CPU training and browser inference benchmarks
├── web/                 the web app and its in-browser inference engine (TypeScript)
├── tests/               Python tests (pytest)
├── scripts/             asset download, link checking, parity fixtures
└── docs/                guides for training, evaluating, exporting and releasing
```

## Philosophy and reproducibility

- **Nothing is scripted.** Every reply is sampled from the model's own weights, token by
  token. There are no canned responses, no hidden prompts (Boop 2's one system prompt is disclosed in its model card) and no external AI services.
- **Same model everywhere.** The browser engine reproduces the PyTorch model: logits agree within
  1e-4 and seeded generations are identical character for character
  ([details](docs/browser-inference.md)). Boop 2 runs 8-bit weights in the browser;
  its greedy replies matched the Python model using the same weights on all 40 test prompts.
- **Everything can be rebuilt.** The dataset scripts regenerate byte-identical data, the training
  script resumes from the released checkpoint, and the browser export is byte-for-byte reproducible.
  The test suite checks all three.
- **Released files never change.** Each model's weights are fixed by SHA-256 checksums in its
  `config.json`. New weights mean a new model version ([versioning](docs/releasing.md)).

## Contributing

Ideas, bug reports and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md),
and report security issues as described in [SECURITY.md](SECURITY.md).

## Licence and attribution

Boop's code, documentation, datasets and model weights are under the [proprietary terms](LICENSE). Third-party training material keeps its own terms; the model cards and dataset notices list it.

**Created and maintained by Evren Phoenix**, who designed Boop's name, personality, purpose and
direction. If you use Boop in your work, please cite it ([CITATION.cff](CITATION.cff)).

**Acknowledgements.** Boop was developed with the help of an AI coding assistant, which wrote and
ran much of the code, training and testing under Evren Phoenix's direction. Boop-1.5 was developed with OpenAI Codex, and Boop-1.6, Boop-1.7 and Boop 2 with Claude (Anthropic). Dialogue data for every Boop-1 generation
is synthetic: it was written for this project and assembled by scripts, with no scraped text or real chats. Boop 2 is different: it learnt from openly licensed and educational web text, public conversation data sets and conversations written by AI models, as its [model card](models/boop-2/model-card.md) sets out.
Boop-1.7 also learned English from 72 public-domain books from Project Gutenberg. Part of Boop-1.7's training ran on
Camber (Camber Cloud) within the free allowance of Evren's account. Boop itself does not depend on any external AI service; it runs entirely on your
own hardware.
