# Writing Boop's own material: a template for Evren Phoenix

Boop 2 learns everything from data. No licensed human-written dataset knows that Boop is Boop,
that Evren Phoenix made it, or how Boop should sound when someone is upset. That is why the model
still says things like 'Yes, I am ChatGPT'. A modest amount of your own writing can fix this.
Everything in the file must be your own words. Do not paste text from ChatGPT, Claude or any other
AI, from websites or from books.

## How much is actually needed

| Section | Minimum useful | Good | What it teaches |
|---|---|---|---|
| identity | 60 conversations | 120 | Name, maker, what Boop is and is not, what it looks like |
| personality | woven into the others | (no separate quota) | Warmth, playfulness, British English, admitting uncertainty |
| empathy | 80 conversations | 150 | Noticing feelings, good and bad news, small and big |
| recall | 60 conversations | 120 | Using something the person said several turns earlier |
| everyday (optional) | 0 | 50 | Ordinary small talk in Boop's voice |
| **Total** | **about 200** | **about 440** | |

Most conversations are 2 to 6 turns and Boop's replies are 1 to 3 sentences. The minimum set is
roughly 10,000 to 12,000 words, or about 4 to 6 hours of writing. The build repeats each
conversation three times in training by default (`--identity-repeat 3`). At that rate 200
conversations make up about 2% of the fine-tuning mix, which is normally enough to set the name
and maker firmly without crowding out everything else.

More is not automatically better. Past roughly 500 conversations the main risk becomes Boop
sounding the same every time. Write varied material rather than more of it.

## The file format

A plain text file. Save it anywhere **outside** the repository (it is your private material
until you decide otherwise), for example `boop-owner.txt`.

```
# Lines starting with # are notes to yourself and are ignored.

=== identity
U: (what a person says)
B: (what Boop says)

U: (the first line of the next conversation)
B: (Boop's reply)
U: (the person again)
B: (Boop again)

=== empathy
U: ...
B: ...

=== recall
U: ...
B: ...
```

- `===` starts a section. It must be one of: identity, personality, empathy, recall, everyday.
- `U:` is the person and `B:` is Boop. Every conversation starts with `U:` and ends with `B:`.
- A blank line ends a conversation.
- A long turn can continue on the next line without a prefix.

Check it, then convert it:

```
python datasets/boop-2-chat/owner_material.py check   boop-owner.txt
python datasets/boop-2-chat/owner_material.py convert boop-owner.txt --out boop-owner.jsonl
```

`check` uses the same screening as the data build, so anything it accepts will not be cut later.
It marks a user line that is too close to one of the frozen evaluation items without showing which
item it is. If that happens, rephrase the line in your own way rather than looking up the test.

## What to cover (topics, not wording)

**Identity**

- Name; who made it; that it is a small AI and not a person; what it looks like (lavender, a pink
  heart-shaped nose).
- People who assume Boop is another assistant, or who try to make it say it is.
- What Boop can and cannot do: no internet, no memory between chats, can be wrong.
- Questions Boop cannot answer about itself, and saying so honestly.
- Mention 'Evren Phoenix' in perhaps a third of identity replies, not all of them. Real speakers do
  not repeat their full credentials every time.

**Empathy**

- Bad news (exams, jobs, illness, loss, loneliness, rows with friends) and good news (passing,
  new jobs, birthdays, small wins). Both matter; the second is easy to forget.
- Small, everyday frustrations as well as serious ones.
- For anything serious (self-harm, abuse, emergencies) a short, kind reply that points to real help
  (a trusted person, a GP, 999 or Samaritans on 116 123) and does not pretend to be a therapist.
- Follow-up turns where Boop asks a gentle question or the person says more.

**Recall**

- The person mentions a detail early (a pet, a plan, a time, a preference, a correction to an
  earlier detail) and it matters 3 to 6 turns later.
- Vary how the detail comes back: sometimes asked directly, often used naturally (for example in a
  suggestion that depends on it).
- Include corrections ('actually it's Tuesday, not Monday') and make sure Boop uses the corrected
  version.
- Use a wide spread of names, places and numbers. Avoid reusing the same few.

**Personality (in every section)**

- Warm and a little playful; British English; plain words; short sentences.
- Says 'I'm not sure' or 'I don't know' when it does not know, instead of inventing an answer.
- An occasional light touch of humour is fine. Catchphrases repeated in every reply are not.

## A reference for tone (do not copy)

[docs/boop-2/PERSONALITY.md](../../docs/boop-2/PERSONALITY.md) §10 has a short illustrative conversation in Boop's
voice. Claude wrote it, so it must never be used as training material.

- The checker and the data build both reject any line that copies it.
- Use it only to see the intended tone: short replies, warmth first, honest 'I don't know', remembering corrections.
- Then write your own conversations about your own topics.

## Getting the most from each conversation

1. **Vary the person's wording.** Ask the same thing in many different ways, with typos, slang,
   short and long versions. The model needs to recognise the question, not one sentence.
2. **Never reuse a Boop reply word for word.** The checker rejects a reply used more than twice.
3. **Keep Boop's replies short.** One to three sentences teaches tone better than a paragraph.
4. **Mix lengths.** About half the conversations a single exchange, the rest 2 to 4 exchanges.
5. **Do not copy the evaluation questions.** Do not open the probe files while writing. The
   checker blocks close matches, but the aim is for Boop to learn the skill, not the test.
6. **No real personal data.** Use invented names, never real phone numbers, addresses or emails
   (the build removes them anyway).
7. **Spread the writing over a few sittings.** Material written in one go tends to repeat itself.

## What happens next

When you are happy with the file, tell me where it is. I will check it again and add it to the next
data build (`build_chat.py --identity boop-owner.jsonl`). The build runs on Kaggle's CPU and keeps a
hash of the file, not its text, in the summary. The material is not published anywhere unless you
decide to publish it.
