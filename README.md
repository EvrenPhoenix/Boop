<p align="center">
  <img src="docs/assets/boop-mascot.svg" width="120" height="120" alt="Boop's mascot: a round lavender creature with a heart-shaped pink nose">
</p>

<h1 align="center">Boop</h1>

<p align="center">
  <strong>Language models, conversational intelligence and creative AI experiences, built in the open.</strong><br>
  <a href="https://evrenphoenix.github.io/Boop/">Chat with Boop</a> ·
  <a href="models/boop-1/model-card.md">Boop-1 model card</a> ·
  <a href="https://github.com/EvrenPhoenix/Boop/releases">Releases</a> ·
  <a href="docs/README.md">Documentation</a>
</p>

<p align="center">
  <a href="https://github.com/EvrenPhoenix/Boop/actions/workflows/ci.yml"><img src="https://github.com/EvrenPhoenix/Boop/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/EvrenPhoenix/Boop/actions/workflows/pages.yml"><img src="https://github.com/EvrenPhoenix/Boop/actions/workflows/pages.yml/badge.svg" alt="Pages deployment status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-8b5cf6" alt="MIT licence"></a>
</p>

Boop is an independent, open-source artificial intelligence project by Evren Phoenix, dedicated to advancing language models, conversational intelligence and creative AI experiences through research, experimentation and continuous innovation.

Every Boop model is trained from scratch, published with its weights, data, training code and evaluation, and runs entirely on your own device.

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
| **Boop-1** | December 2026 | 1,036,672 | 256 characters | Available | [Model card](models/boop-1/model-card.md) · [Files](models/boop-1/README.md) · [Release `boop-1-v1.0.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.0.0) |

Boop-1 is a character-level, GPT-style transformer trained in 90.6 minutes on a 4-core CPU.
It has a stable identity and a cute, playful voice, and it is a deliberately small first step:
it cannot copy names or numbers from a conversation, and its arithmetic is unreliable.
See the [model card](models/boop-1/model-card.md) for the full evaluation.

Future generations live alongside it in [`models/`](models/registry.json); the web app and the Python
tools pick them up from the registry. See [Adding a new model generation](docs/training-new-models.md).

## Quick start

### In your browser

Open **<https://evrenphoenix.github.io/Boop/>**. The model (about 4 MB) downloads once, is checked
against its SHA-256 checksum and then runs on your device in a Web Worker. Conversations are saved
only in your browser's local storage, and you can delete them at any time.

### In Python

```bash
git clone https://github.com/EvrenPhoenix/Boop.git
cd Boop
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # or any PyTorch 2.1+ build
pip install -e .

boop-chat                                   # chat in the terminal (/reset, /temp 0.5, /quit)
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
python scripts/download_assets.py            # .pt files for the default model
python scripts/download_assets.py --all      # everything
```

## Repository structure

```
Boop/
├── models/              one folder per model generation, plus registry.json
│   └── boop-1/          weights, config, tokeniser, model card, browser export
├── src/boop/            Python package: architecture, tokeniser, inference, export, chat
├── training/boop-1/     the training script, logs and the recipe that produced Boop-1
├── datasets/boop-1/     dataset versions 1 and 2 and the scripts that generate them
├── evaluations/boop-1/  evaluation script and published results
├── benchmarks/          CPU training and browser inference benchmarks
├── web/                 the web app and its in-browser inference engine (TypeScript)
├── tests/               Python tests (pytest)
├── scripts/             asset download, link checking, parity fixtures
└── docs/                guides for training, evaluating, exporting and releasing
```

## Philosophy and reproducibility

- **Nothing is scripted.** Every reply is sampled from the model's own weights, character by
  character. There are no canned responses, no hidden prompts and no external AI services.
- **Same model everywhere.** The browser engine reproduces the PyTorch model: logits agree within
  1e-4 and seeded generations are identical character for character
  ([details](docs/browser-inference.md)).
- **Everything can be rebuilt.** The dataset scripts regenerate byte-identical data, the training
  script resumes from the released checkpoint, and the browser export is byte-for-byte reproducible.
  The test suite checks all three.
- **Released files never change.** Each model's weights are fixed by SHA-256 checksums in its
  `config.json`. New weights mean a new model version ([versioning](docs/releasing.md)).

## Contributing

Ideas, bug reports and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md),
and report security issues as described in [SECURITY.md](SECURITY.md).

## Licence and attribution

Boop is released under the [MIT licence](LICENSE): the code, the datasets and the model weights.

**Created and maintained by Evren Phoenix**, who designed Boop's name, personality, purpose and
direction. If you use Boop in your work, please cite it ([CITATION.cff](CITATION.cff)).

**Acknowledgements.** Boop was developed with the help of an AI coding assistant, which wrote and
ran much of the code, training and testing under Evren Phoenix's direction. Boop-1's training data
is synthetic: it was written for this project and assembled by scripts, with no scraped or
third-party text. Boop itself does not depend on any external AI service; it runs entirely on your
own hardware.
