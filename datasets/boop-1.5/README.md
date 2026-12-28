# Dialogue dataset v4

Evren Phoenix's Boop project, [proprietary terms](../../LICENSE). Codex wrote synthetic conversations and generation code under Evren's direction. The only reused text is from Boop's earlier synthetic training data. No crawled text, chat histories, pretrained tokenisers or external inference services were used.

| Split | Conversations or probes | Exchanges | ASCII bytes |
|---|---:|---:|---:|
| Initial training | 17,421 | 29,682 | 2,045,615 |
| Added for refinement | 14,405 | 14,405 | 1,096,054 |
| Validation | 86 | 106 | 6,478 |
| Final behaviour test | 71 | One scored reply per prompt | See [test.txt](v4/test.txt) |

The training text has 7,084 multi-turn dialogues and 14,026 distinct Boop lines. The builder starts from [310 question variants in 30 groups](v4/dialogue.txt), adds case, punctuation and address variations, and combines exchanges. It contrasts questions about the assistant with recall of the user's name. It includes corrections, refusals, British and American spellings, negative and positive news, jokes, simple facts, limits on abilities and gentle replies. Additional exercises include invented names, pets, random identifiers, leading zeroes, dashed spelling, single-digit addition and subtraction, topic-conditioned songs and stories, and follow-up questions.

For continuity, the generator checks the SHA-256 of the v3 training prefix and samples 3,000 dialogues after excluding numbers and old version explanations. It relabels the model as Boop-1.5. New invented names and strings use the v3 word filter. The seeded sample and lexical frequency table are computed on training text alone. The 1,024 entries in [the vocabulary](v4/tokenizer.json) encode the full training file in 813,815 tokens, versus 2,045,615 under the old character tokeniser. Training samples dialogues individually, removing separating blank lines.

## Refinement

The base model struggled with extra details in user messages. A second, deterministic generator, [refine.py](v4/refine.py), adds 14,405 examples with longer requests, new settings for emotional statements, varied politeness and conversational asides. It draws copying targets and arithmetic facts only from the base training split, with no change to the tokeniser. The second phase samples from both training files. Its seed for data generation is 415. The augmented examples reuse many reply strings. Context additions can sound awkward or make the user's wording ambiguous.

## Separation and limitations

Validation uses 20 separately written language cases, 20 two-turn introductions, 40 copy tasks and six operations on three reserved operand pairs. It is deliberately sensitive to copying. The invented validation names share a pattern. The full test consists of independently written prompts with goals in the third field. A tilde separates turns in the second field. Neither generator reads the test. Its questions were finalised after training began and before final model selection or any test generations.

The [split audit](../../evaluations/boop-1.5/check_split.py) rejects a final user question matching any published training or validation user line after removing punctuation, whitespace and case distinctions. It checks test copy values and names and the new model's reserved unordered arithmetic pairs. Previous models may have seen the arithmetic facts. Common history lines, reply styles and familiar stems such as the verb “repeat” intentionally recur across splits. Holdouts measure different degrees of novelty, from new values to entirely new situations. This is a small, template-heavy English corpus. Replies can be generic, unrelated turns can sit together, and exact lines can be memorised. Spelling variations and punctuation sometimes look unnatural.

## Rebuild with Python 3.12

From a checkout with Boop installed, run

```bash
python datasets/boop-1.5/v4/build_dataset.py
python datasets/boop-1.5/v4/refine.py
(cd datasets/boop-1.5 && sha256sum -c SHA256SUMS.txt)
python evaluations/boop-1.5/check_split.py
```

The seed is 150415. The combined training and validation text is tracked. Their separate files are regenerated and also supplied in the release archive. The archive includes the generator's dependencies from previous generations.
