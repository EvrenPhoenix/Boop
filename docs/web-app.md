# The web app

The site at <https://evrenphoenix.github.io/Boop/> is a static app in `web/`, built with Vite and
TypeScript. It has no backend and uses no external services: fonts are bundled, and the model files
are served from the same site.

## Develop

```bash
cd web
npm ci
npm run dev          # http://localhost:5173 (copies models/ into public/models first)
npm test             # engine parity with PyTorch (vitest)
npm run build        # production build in dist/, for the /Boop/ base path
npm run check-dist   # every referenced file present, model checksums verified
npm run test:e2e     # Playwright: desktop and mobile, against the built site
npm run bench        # inference speed in Chromium
npm run screenshots -- --out ../docs/assets/screenshots   # after a build
```

`npm run sync-models` (run automatically by `dev`, `build` and `test`) copies each available model's
browser files from `models/` into `public/models/` and writes the app's model list from
`models/registry.json`. `public/models/` is generated, not committed.

To build for another location, set `BOOP_BASE`, for example `BOOP_BASE=/ npm run build`.
To run the browser tests against the deployed site:
`BOOP_E2E_URL=https://evrenphoenix.github.io/Boop/ npm run test:e2e`.

## Features

- Streaming replies, Stop (button or Esc), Regenerate, Copy
- Several chats, saved only in this browser (local storage), with delete and delete all
- Temperature, top-k, maximum length and memory (how many previous exchanges Boop sees)
- A model selector filled from the registry: Boop-1.7 (the default), Boop-1.6, Boop-1.5, Boop-1.1 and Boop-1, with the choice remembered
- Model information: parameters, download size, engine mode, limitations, links and credit
- Light and dark themes (following the system by default), responsive layout and reduced motion
- Accessible: keyboard operable, labelled controls, live announcements for screen readers
- Clear errors with a retry when the model cannot be downloaded or verified

## Privacy

Everything you type stays in your browser. The app makes no requests except for its own files.
Chats are kept in `localStorage` (`boop.conversations.v1`) and settings in `boop.settings.v1`;
deleting chats in the app or clearing site data removes them. The model files are kept in Cache
Storage (`boop-models-v1`) so that later visits do not download them again.

## Deployment

`.github/workflows/pages.yml` builds and deploys the site to GitHub Pages on every push to `main`
that touches `web/` or `models/`, and can also be run by hand. The repository's Pages source must
be set to **GitHub Actions** (Settings → Pages → Build and deployment → Source).
