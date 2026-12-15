import { defineConfig } from 'vite';

// GitHub Pages serves the site from /Boop/; override with BOOP_BASE for other hosts.
// `vite preview` reports command 'serve' with isPreview set, and must use the same base as the build.
export default defineConfig(({ command, isPreview }) => ({
  base: command === 'build' || isPreview ? (process.env.BOOP_BASE ?? '/Boop/') : '/',
  build: { target: 'es2020', sourcemap: true, assetsInlineLimit: 0 },
  worker: { format: 'es' },
  test: { include: ['tests/**/*.test.ts'], testTimeout: 60000 },
}));
