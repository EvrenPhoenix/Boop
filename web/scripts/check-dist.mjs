// Checks a built site (dist/) for missing assets before it is deployed.
//
//   npm run build && npm run check-dist
//
// * every src/href in index.html under the site's base path exists in dist/;
// * every file named in the built CSS (fonts) and JS (worker, chunks) exists;
// * models/registry.json lists each model's manifest, and each manifest's weights
//   file exists with the declared size and SHA-256.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

const dist = resolve(process.argv[2] ?? 'dist');
const base = process.env.BOOP_BASE ?? '/Boop/';
const problems = [];
let checked = 0;

function expectFile(rel, from) {
  checked++;
  if (!existsSync(join(dist, rel))) problems.push(`${from}: missing ${rel}`);
}

const html = readFileSync(join(dist, 'index.html'), 'utf8');
for (const [, url] of html.matchAll(/(?:src|href)="([^"]+)"/g)) {
  if (/^(https?:|mailto:|#|data:)/.test(url)) continue;
  let rel;
  if (url.startsWith(base)) rel = url.slice(base.length);
  else if (!url.startsWith('/')) rel = url.replace(/^\.\//, '');
  else {
    problems.push(`index.html: ${url} is outside the base path ${base}`);
    continue;
  }
  expectFile(rel.split(/[?#]/)[0] || 'index.html', 'index.html');
}

for (const file of readdirSync(join(dist, 'assets'))) {
  if (!/\.(css|js)$/.test(file)) continue;
  const text = readFileSync(join(dist, 'assets', file), 'utf8');
  for (const [, name] of text.matchAll(/(?:\/|"|')([\w.-]+-[\w-]{8}\.(?:woff2?|js|css|svg|png))/g)) {
    expectFile(join('assets', name), `assets/${file}`);
  }
}

const registry = JSON.parse(readFileSync(join(dist, 'models/registry.json'), 'utf8'));
for (const model of registry.models) {
  const manifestPath = model.manifest;
  expectFile(manifestPath, 'models/registry.json');
  if (!existsSync(join(dist, manifestPath))) continue;
  const manifest = JSON.parse(readFileSync(join(dist, manifestPath), 'utf8'));
  const weights = join(manifestPath, '..', manifest.weights.file);
  expectFile(weights, manifestPath);
  if (!existsSync(join(dist, weights))) continue;
  const bytes = readFileSync(join(dist, weights));
  if (bytes.length !== manifest.weights.bytes) problems.push(`${weights}: ${bytes.length} bytes, expected ${manifest.weights.bytes}`);
  const sha = createHash('sha256').update(bytes).digest('hex');
  if (sha !== manifest.weights.sha256) problems.push(`${weights}: sha256 ${sha} does not match the manifest`);
}

if (problems.length) {
  console.error(`dist check failed:\n  ${problems.join('\n  ')}`);
  process.exit(1);
}
console.log(`dist check passed: ${checked} referenced files present, model weights verified`);
