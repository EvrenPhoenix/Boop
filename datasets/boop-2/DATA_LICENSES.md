# Boop 2 data: sources, licences and permissions

Boop 2 was trained only on text that is in the public domain or openly licensed for this use, plus
human-written dialogue released under Apache-2.0. No text was written by Claude or any other AI
model for training, and none of Boop-1's synthetic conversations were used. The machine-readable
record is [sources.json](sources.json) (pinned revisions and file hashes) and the build manifest
(`manifest.json` in the private build output, summarised in [build-summary.json](build-summary.json)).

**Code, model and data licences are separate.** See the [project terms](../../LICENSE) for code. Earlier MIT grants remain valid. The weights are released under the
licence in `models/boop-2/model-card.md`. The training text itself is **not redistributed** by this
project: the scripts here re-create it from the pinned upstream files.

## How admission works

Every document carries its own licence in the Common Pile metadata. [filters.py](filters.py)
admits a document only if that string is:

| Admitted class | Licence text matched | Conditions we follow |
|---|---|---|
| Public domain | `Public Domain` | none in the US; see the territorial note below |
| CC0 | `Creative Commons Zero …` | none |
| CC BY (any version) | `Creative Commons - Attribution - …` exactly | attribution: every admitted document is listed in `attribution.csv.gz` with its title, author, URL and licence |
| Open Parliament Licence v3.0 | `Open Parliament Licence …` | attribution statement below |
| Open Government Licence v3.0 | `Open Government Licence …` | attribution statement below |

Everything else is rejected and counted: any Share-Alike, NonCommercial or NoDerivatives licence,
and any missing, unknown or unrecognised licence string. Share-Alike text (for example Wikipedia and
Stack Exchange) was excluded on purpose, because whether model weights are an adaptation that must
carry the same licence is unsettled.

OpenAssistant `oasst2` is released under Apache-2.0 by its maintainers; its messages were written by
volunteers under the project's contribution terms. We keep its NOTICE-style attribution below.

## Sources

| Source (Hugging Face, pinned revision) | Role | Licence basis | Used for |
|---|---|---|---|
| `common-pile/project_gutenberg_filtered` | books, narrative | public domain (US) | pre-training |
| `common-pile/pre_1929_books_filtered` (publication year ≤ 1900) | books | public domain (US; pre-1929) | pre-training |
| `common-pile/library_of_congress_filtered` (year ≤ 1900) | books | public domain | pre-training |
| `common-pile/uk_hansard_filtered` | British parliamentary debate and answers | Open Parliament Licence | pre-training |
| `common-pile/usgpo_filtered` | US government publications | public domain (US federal works) | pre-training |
| `common-pile/doab_filtered` | open-access academic books | CC BY only | pre-training |
| `common-pile/pressbooks_filtered` | open textbooks | CC BY, CC0, public domain | pre-training |
| `common-pile/libretexts_filtered` | open textbooks (maths, science) | CC BY only | pre-training |
| `common-pile/oercommons_filtered` | open educational resources | public domain | pre-training |
| `common-pile/news_filtered` | news | CC BY only | pre-training |
| `common-pile/foodista_filtered` | recipes and cooking | CC BY | pre-training |
| `common-pile/peS2o_filtered` | scientific papers | CC BY / CC0 only | pre-training |
| `common-pile/arxiv_abstracts_filtered` | abstracts | CC0 (arXiv metadata licence) | pre-training |
| `OpenAssistant/oasst2` (English trees, reviewed messages) | human dialogue | Apache-2.0 | conversation tuning |

Revisions and SHA-256 hashes of every file are in [sources.json](sources.json); acquisition checks
each one before anything is read.

### Considered and not used

| Candidate | Reason |
|---|---|
| `common-pile/wikimedia_filtered`, `stackexchange_filtered` | CC BY-SA (share-alike) |
| `common-pile/youtube_filtered` | no language metadata; mostly automatic transcripts |
| `common-pile/cccc_filtered`, `ubuntu_irc_filtered` | web and chat text with mixed licences and more private data; not needed |
| `common-pile/data_provenance_initiative_filtered` | instruction data that may include AI-generated text |
| Boop-1.x datasets | synthetic dialogue from a program written for this project; excluded by the Boop 2 brief |

## Territorial note on public-domain books

The Common Pile marks books as public domain under US law (published before 1929). Kaggle processes
the data in the US. The UK term is the author's life plus 70 years, so a book published in the US
before 1929 can still be in copyright in the UK. To reduce this risk the two book sources with a
known publication year were limited to works published in **1900 or earlier**. Project Gutenberg
items have no year in the metadata and were not individually checked. This project distributes model
weights, not the books; whether training on such works is permitted is a legal question we have not
resolved, and we state it rather than hide it.

## Required notices

- Contains Parliamentary information licensed under the Open Parliament Licence v3.0.
- Contains public sector information licensed under the Open Government Licence v3.0 (where any
  such document was admitted).
- OpenAssistant Conversations Dataset (oasst2), © LAION and contributors, Apache License 2.0.
- CC BY documents: see `attribution.csv.gz` (title, author, URL and licence of each document used).
- The Common Pile v0.1 (Kandpal et al., 2025) assembled and filtered the openly licensed sources.

## Filtering and privacy

Documents are cleaned (line endings, control characters) without changing punctuation or spelling,
then dropped when they are too short, contain secrets (API keys, private keys, signed URLs), have
broken encodings, are mostly non-letters, look non-English or OCR-damaged, are repetitive, or are
contact lists. E-mail addresses and ID-like or card-like numbers are replaced with placeholders.
Dialogue messages are dropped for: not English, deleted, failed review, synthetic, high spam,
toxicity, private-information, hate or sexual-content labels, low quality or failed task (assistant
replies), private identifiers or secrets, broken encoding, or an assistant claiming another identity
(Open Assistant, ChatGPT and so on). A dropped message removes its replies too.

Exact duplicates are removed across all sources; copies and chunks of the same book (same title and
author) are kept in one split and in one source only. Splits are made by work, conversation tree
or URL before tokenising. OpenAssistant's official validation trees are divided into dev and test;
its training trees are used for training only.

Any training text that shares an 8-word sequence with a Boop 2 or Boop-1.7 evaluation probe, or a
dialogue prompt identical to a probe, was dropped. Only hashes of the probes reached the build.

## Counts

Accepted and rejected counts per source and reason, token counts per split, and packing statistics
are in [build-summary.json](build-summary.json).

| Source | Licences admitted | Train documents | Train tokens | Rejected |
|---|---|---:|---:|---:|
| project_gutenberg | public-domain (5,291) | 5,264 | 450,118,211 | 23 |
| uk_hansard | open-parliament-licence (6,271) | 6,245 | 250,039,788 | 108 |
| doab | cc-by (28,279) | 28,199 | 200,025,280 | 2,328 |
| pre_1929_books | public-domain (1,486) | 1,464 | 150,159,171 | 3,621 |
| pressbooks | cc-by (40,881), cc0 (1,779), public-domain (2,840) | 45,430 | 118,054,941 | 8,955 |
| usgpo | public-domain (11,629) | 11,564 | 100,021,089 | 2,199 |
| library_of_congress | public-domain (1,485) | 1,471 | 100,017,453 | 2,392 |
| libretexts | cc-by (23,361), public-domain (1,132) | 24,390 | 60,902,814 | 15,556 |
| news | cc-by (53,969) | 53,733 | 50,462,439 | 72,704 |
| arxiv_abstracts | cc0 (252,401) | 251,350 | 50,000,165 | 42,215 |
| foodista | cc-by (53,200) | 52,985 | 21,827,415 | 12,440 |
| oercommons | cc-by (4,358), public-domain (193) | 4,532 | 11,308,976 | 698 |
| peS2o | none | 0 | 0 | 70,062 |

Pretraining: 1,563,388,379 tokens in 1,525,257 rows of 1,024.
Dialogue (OASST2, English, Apache-2.0): 21,827 training conversations,
5,832,766 assistant target tokens; 601 dev and 517 test conversations.
Every peS2o document was rejected: none carried a per-document licence in the admitted set, so the
source contributes nothing. Tokeniser: 20,480 entries, SHA-256 `a8770b161146a83ac27076d1bdbcf31b41962122b8ce5fd950c0e3a6f44c1120`.


## Later rounds (18 to 27 December 2026)

The statements above describe the **first build** only. Later rounds, on the owner's instruction (see
[DIRECTIVE.md](../../docs/boop-2/DIRECTIVE.md)), added material that changes two of them:

- **Text written by AI models is now part of the conversation data:** programs written by Claude, and conversations
  generated by Qwen3-30B-A3B and Qwen3-14B (both Apache 2.0).
- **Share-alike text is now included:** SQuAD 2.0 passages (CC BY-SA 4.0) in conversation tuning, and, in the continued
  pre-training runs k2 and k3, Wikipedia (CC BY-SA 4.0) alongside FineWeb-Edu (ODC-BY 1.0). Whether a released model
  used k3 is stated in its model card.

The records are [the continued pre-training summary](../boop-2-cpt/build-summary-k2.json) and the
`build-summary-*.json` files in [boop-2-chat](../boop-2-chat/).
