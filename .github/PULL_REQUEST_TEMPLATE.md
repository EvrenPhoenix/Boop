## What this changes

<!-- What and why. Link the issue if there is one. -->

## How it was checked

<!-- Commands run and what you saw. Mark anything you could not test. -->

- [ ] `python -m pytest -q`
- [ ] `cd web && npm test && npm run build && npm run check-dist`
- [ ] `cd web && npm run test:e2e` (for UI changes)
- [ ] `python scripts/check_links.py` (for documentation changes)

## Checklist

- [ ] No released, checksummed file under `models/` was changed
- [ ] Nothing Boop says is scripted; no external AI services or third-party requests were added
- [ ] Documentation and `CHANGELOG.md` are updated where needed
