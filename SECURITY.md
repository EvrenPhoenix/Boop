# Security policy

## Reporting a vulnerability

Please report security issues privately using GitHub's
[private vulnerability reporting](https://github.com/EvrenPhoenix/Boop/security/advisories/new),
not in a public issue. Include what you found, how to reproduce it and its likely impact.
You should receive a reply within a week.

## Scope

- The web app (https://evrenphoenix.github.io/Boop/), for example anything that could leak
  conversations, run injected script, or load a model file that has not been verified
- The Python package and scripts in this repository
- The integrity of released files and their checksums

Boop's models are small experimental language models. Wrong or odd answers are known limitations,
not security issues; please report them as ordinary issues.

## Notes for users

- `.pt` files are Python pickles and can run code when loaded. Load only files whose SHA-256 matches
  the checksums published in this repository (`scripts/download_assets.py` checks them for you).
- The web app verifies the model's SHA-256 before using it, and runs entirely in your browser.
