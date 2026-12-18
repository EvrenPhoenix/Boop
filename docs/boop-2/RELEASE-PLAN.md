# Boop 2 release plan

A release happens only after phase B development produces a candidate that passes the unchanged promotion rules in
[RULES.md](../../evaluations/boop-2/RULES.md). The rules are never weakened to make a release possible. If the candidate
fails, it is preserved privately with a full report, and Boop-1.7 stays the default.

## 1. Gates, in order

1. **Development.** On DEV and DEV2 the candidate must be at least level with Boop-1.7, within noise, on:
   - the official score;
   - the strict score;
   - Claude-assisted blind ratings.

   If it is not, FINAL is not run.
2. **The single final run.** Run FINAL, TEST, the historical and supplementary sets once, on Kaggle T4 x2, for:
   - Boop-1.7;
   - the original Boop 2 (`orig_best-sft`, update 313);
   - the strongest previous Boop 2 (c5k1 end with rp1.3x);
   - the final candidate.

   The run also covers:
   - memorisation and privacy probes;
   - repetition;
   - generation stability;
   - the quantisation comparison.

   Automatic, Claude-assisted and genuine human results are reported in separate sections.
3. **Promotion to default** requires all four RULES.md conditions:
   1. TEST is higher than Boop-1.7's, with the paired 95% interval above 0.
   2. No critical category is more than 10 points below Boop-1.7.
   3. Browser export verified in automated browser tests, with measured speed and memory.
   4. Licences, privacy filtering and checksums verified.

   The round-two targets (FINAL above 55%, identity above 90%, emotion above 80%, recall5 above 35%, repetition below
   5%) are reported honestly whether or not they are met.
4. **Labelled candidate.** If the candidate improves on Boop-1.7 but fails a promotion condition, it may ship as a
   labelled, non-default model. This needs the owner's agreement and is recorded in the release notes.

## 2. Browser format

Measured on 18 December for the original Boop 2:

| Format | Size | Held-out bpb | Greedy agreement | DEV change | Result |
|---|---|---|---|---|---|
| float32 (403 MB) | 403 MB | – | – | – | Reference only |
| int8 | 101.6 MB | +0.007% | 75% | −3.0 | Fails (needs at least 90% greedy agreement) |
| int4 with int8 embedding | 64.0 MB | +1.0% | 12.5% | −3.2 | Fails |

Greedy agreement fails because this model sits close to looping, so tiny numerical changes flip greedy paths. Work to do
in phase B:

- Re-measure with rp1.3x decoding, which makes the model less brittle.
- Try fp16, and mixed int8 with sensitive tensors kept in fp16: embeddings, the final norm, the first and last blocks.
- Ship the smallest format that passes the RULES.md table.

The calculated engine memory is 177 MB for int8 and 139 MB for int4. Report measured figures only from real browsers
on real devices.

## 3. Distribution (GitHub only)

The arrangement follows the 1.x convention:

- browser shards and the manifest under `models/boop-2.x/browser/`, served by GitHub Pages;
- PyTorch weights and `SHA256SUMS.txt` on an orphan `assets/boop-2.x` branch;
- a GitHub Release `boop-2-v2.0.0`, published by the existing 'Release a model' workflow.

**Check the limits before choosing.** GitHub's limits can change, so verify them on the day from GitHub's
documentation. As last known:

| Limit | Value |
|---|---|
| Files in git | 100 MB hard, with a warning at 50 MB |
| Release assets | 2 GiB each |
| Pages published site | 1 GB at most |
| Pages bandwidth | 100 GB a month, soft |
| Release asset downloads | No CORS headers, so the browser app cannot fetch them directly |

**Planned approach:**

- **Browser shards.** Keep them at 8 MB or less each, inside the Pages site. An int8 Boop 2 (about 102 MB), plus the 1.x
  models, stays well under 1 GB. At about 100 MB a download, the soft bandwidth limit allows roughly 1,000 first-time
  downloads a month. Verified caching (Cache Storage, checked against the manifest's SHA-256) keeps repeat visits free.
  Document this limit in the model card.
- **No external hosts.** No Cloudflare, Modal, paid storage or other external host without separate approval.
- **Never published:**
  - optimiser states;
  - resumable checkpoints;
  - unreleased experiment weights;
  - private records.

## 4. Release contents

Follow [docs/releasing.md](../releasing.md), and add:

- **`models/boop-2.x/config.json`**, registry entry, and summary and limitation texts written from the measured results.
- **Model card**, covering:
  - architecture (12 blocks, width 768, 12×64 heads, RoPE, pre-RMSNorm, SwiGLU 2048, tied embeddings, 100,682,496
    parameters, BPE 20,480, context 1,024);
  - training tokens and compute;
  - data sources and licences (`datasets/boop-2*/DATA_LICENSES.md`, attribution files);
  - the system prompt as a disclosed input;
  - evaluation;
  - limitations;
  - responsible use;
  - credit to Evren Phoenix.
- **Release notes** `docs/releases/boop-2-v2.0.0.md`, a `CHANGELOG.md` entry, and README updates.
- **Security review.** Check dependencies, including the open Dependabot PRs #16 and #17. TypeScript 7 is a major
  compiler change and needs its own test pass.
- **Rollback.** Keep a tested path back to Boop-1.7 (see [RECOVERY.md](RECOVERY.md)).

## 5. Website work before release

Some of this is already in progress on `main` (browser engine v4, the chat UI):

**Engine**

- WebGPU with a CPU/WASM fallback.
- KV cache.
- Streaming, stop and regenerate.

**Downloads**

- Confirmation before downloading, with the remaining size and progress.
- Cancel and resume.
- Verified caching.

**Chat**

- Context management as in [PERSONALITY.md](PERSONALITY.md) §6.
- Markdown and code formatting.
- Copy.

**Interface and access**

- Light and dark themes.
- Mobile layout.
- Accessibility checks.
- Clear model information.
- A clear privacy explanation.

**Constraints**

- All 1.x models stay selectable and working.
- Pushing to `main` with changes under `web/` or `models/` deploys the site, so only merge to `main` deliberately.

## 6. After publication

Verify each of the following, then record the results in the release report:

- the release exists, every asset downloads, and the checksums match;
- the Pages deployment succeeded and the live registry is correct;
- Boop 2 loads and generates on real supported hardware;
- the 1.x models still work;
- there are no critical console errors;
- the site works on mobile;
- no network requests leave the site;
- the documentation links work;
- no Kaggle jobs are left running.
