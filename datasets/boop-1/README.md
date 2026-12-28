# Boop-1 datasets

All of Boop-1's training text is **synthetic**: short dialogues written for this project and
assembled at random from hand-written pieces by a Python script. No scraped or third-party text is
used, so there are no outside licences to track. Both versions are covered by the project's [proprietary terms](../../LICENSE).

| Version | Folder | Used for | Size |
|---|---|---|---|
| 1 | [`v1/`](v1) | Training phase 1 (steps 0 to 4,499) | about 2.6 million characters |
| 2 | [`v2/`](v2) | Training phase 2 (steps 4,500 to 7,499) and all evaluation | about 2.6 million characters, 8,767 conversations |

Version 2 changes from version 1: sum answers always restate the question, users introduce
themselves with invented names as well as common ones, and copy-dependent skills appear more often.

Each folder holds `build_dataset.py` and its output `boop_dataset.txt`. Running the script also
writes `train.txt` and `val.txt` (a 95/5 split by conversation). The splits are not stored in git
because they are reproducible; they are in the release's `boop-1-datasets.zip`.

```bash
python datasets/boop-1/v2/build_dataset.py
sha256sum -c datasets/boop-1/SHA256SUMS.txt     # run from datasets/boop-1/
```

The scripts are deterministic: they regenerate every file byte for byte, which
`tests/test_datasets.py` checks. Format:

```
User: who made you?
Boop: Evren Phoenix made me! I'm very grateful. :3
```

Conversations are separated by blank lines. Typing is deliberately messy (random lower case,
missing punctuation) and spelling follows British English.

**Note on evaluation.** The validation split is drawn from the same templates as the training split,
so validation loss measures how well a model learned this small world, not general English.
