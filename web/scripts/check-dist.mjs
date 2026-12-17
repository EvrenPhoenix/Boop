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
  if (manifest.format_version === 4) {
    // sharded format: the tokeniser and every shard, each with its own size and SHA-256
    let total = 0;
    for (const f of [{ ...manifest.tokenizer }, ...manifest.shards]) {
      const rel = join(manifestPath, '..', f.file);
      expectFile(rel, manifestPath);
      if (!existsSync(join(dist, rel))) continue;
      const bytes = readFileSync(join(dist, rel));
      if (bytes.length !== f.bytes) problems.push(`${rel}: ${bytes.length} bytes, expected ${f.bytes}`);
      if (createHash('sha256').update(bytes).digest('hex') !== f.sha256) problems.push(`${rel}: sha256 does not match the manifest`);
      if (f.offset !== undefined) total += f.bytes;
    }
    if (total !== manifest.total_bytes) problems.push(`${manifestPath}: shards hold ${total} bytes, expected ${manifest.total_bytes}`);
    continue;
  }
  const weights = join(manifestPath, '..', manifest.weights.file);
  expectFile(weights, manifestPath);
  if (!existsSync(join(dist, weights))) continue;
  const bytes = readFileSync(join(dist, weights));
  if (bytes.length !== manifest.weights.bytes) problems.push(`${weights}: ${bytes.length} bytes, expected ${manifest.weights.bytes}`);
  const sha = createHash('sha256').update(bytes).digest('hex');
  if (sha !== manifest.weights.sha256) problems.push(`${weights}: sha256 ${sha} does not match the manifest`);
}

// GitHub Pages limits (checked against docs on 17 December 2026): 1 GB published site, files under 100 MiB.
let siteBytes = 0;
const walk = (d) => { for (const e of readdirSync(d, { withFileTypes: true })) { const p = join(d, e.name); if (e.isDirectory()) walk(p); else { const n = readFileSync(p).length; siteBytes += n; if (n >= 100 * 1024 * 1024) problems.push(`${p}: ${n} bytes is over 100 MiB`); } } };
walk(dist);
if (siteBytes > 1e9) problems.push(`site is ${siteBytes} bytes, over the 1 GB Pages limit`);
console.log(`site size ${(siteBytes / 1e6).toFixed(1)} MB`);

if (problems.length) {
  console.error(`dist check failed:\n  ${problems.join('\n  ')}`);
  process.exit(1);
}
console.log(`dist check passed: ${checked} referenced files present, model weights verified`);
