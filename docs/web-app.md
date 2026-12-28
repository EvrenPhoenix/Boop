# The web app

The site at <https://evrenphoenix.github.io/Boop/> is a static app in `web/`, built with Vite and
TypeScript. It has no backend and uses no external services: it uses your device's own fonts, and the
model files are served from the same site.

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
npm run screenshots -- --out ../docs/assets/screenshots   # after a build; runs the default model
```

`npm run sync-models` (run automatically by `dev`, `build` and `test`) copies each available model's
browser files from `models/` into `public/models/` and writes the app's model list from
`models/registry.json`. `public/models/` is generated, not committed.

To build for another location, set `BOOP_BASE`, for example `BOOP_BASE=/ npm run build`.
To run the browser tests against the deployed site:
`BOOP_E2E_URL=https://evrenphoenix.github.io/Boop/ npm run test:e2e`.

## The page

A chat page and nothing else: the chat list in a sidebar (a drawer on phones), the model menu at the top and one box to
type in. There are no buttons for things Boop cannot do, such as attaching files or speaking.

- Streaming replies, Stop (button or Esc), Regenerate, Copy
- Several chats, grouped by date and saved only in this browser, each with a menu to rename, export or delete it
- New chat with Ctrl+Shift+O (⌘+Shift+O on a Mac); the sidebar can be hidden
- Settings: appearance (system, light or dark), temperature, top-k, maximum reply length, memory (how many previous
  exchanges Boop sees) and delete all chats
- A model menu filled from the registry, with the choice remembered; a large download asks first
- Model information: parameters, download size, engine, limitations, links and credit
- Accessible: keyboard operable, labelled controls, live announcements for screen readers, reduced motion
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
