// Copy each available model's browser files from ../models into public/models/,
// and write public/models/registry.json for the app. Run automatically before
// dev, build and test (public/models/ is not committed: models/ is the source).
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { Buffer } from 'node:buffer';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const web = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const repo = resolve(web, '..');
const out = join(web, 'public', 'models');
const REPO_URL = 'https://github.com/EvrenPhoenix/Boop';

const registry = JSON.parse(readFileSync(join(repo, 'models', 'registry.json'), 'utf8'));
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });

const models = [];
const sha256 = (b) => createHash('sha256').update(b).digest('hex');

/** Format 4 (Boop 2): copy or fetch every shard, verifying each against the committed manifest. */
async function syncV4(m, manifestPath, manifest) {
  const dest = join(out, m.id);
  mkdirSync(dest, { recursive: true });
  const cacheDir = join(web, '.model-cache', m.id);
  mkdirSync(cacheDir, { recursive: true });
  for (const f of [manifest.tokenizer, ...manifest.shards]) {
    let bytes = null;
    for (const p of [join(dirname(manifestPath), f.file), join(cacheDir, f.file)]) {
      if (existsSync(p)) { const b = readFileSync(p); if (b.length === f.bytes && sha256(b) === f.sha256) { bytes = b; break; } }
    }
    if (!bytes && m.browser_download_base) {
      // Build-time download from the pinned GitHub release (server side, so no browser redirects).
      const res = await fetch(`${m.browser_download_base}/${f.file}`);
      if (!res.ok) throw new Error(`Could not fetch ${f.file} for ${m.id} (HTTP ${res.status})`);
      const b = Buffer.from(await res.arrayBuffer());
      if (b.length !== f.bytes || sha256(b) !== f.sha256) throw new Error(`${f.file} for ${m.id} failed its checksum`);
      writeFileSync(join(cacheDir, f.file), b);
      bytes = b;
    }
    if (!bytes) throw new Error(`Missing ${f.file} for ${m.id}: not in the repository, the cache or a release`);
    writeFileSync(join(dest, f.file), bytes);
  }
  copyFileSync(manifestPath, join(dest, 'manifest.json'));
  return manifest.total_bytes + manifest.tokenizer.bytes;
}

for (const m of registry.models) {
  if (!['available', 'candidate'].includes(m.status) || !m.browser_manifest) continue;
  if (m.status === 'candidate' && !m.web) continue;
  const manifestPath = join(repo, m.browser_manifest);
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
  if (manifest.format_version === 4) {
    const total = await syncV4(m, manifestPath, manifest);
    const cfg = JSON.parse(readFileSync(join(repo, m.path, 'config.json'), 'utf8'));
    models.push({
      id: m.id, name: m.name, generation: m.generation, version: m.version, parameters: m.parameters, summary: m.summary,
      default: Boolean(m.default), manifest: `models/${m.id}/manifest.json`, weightsBytes: total, format: 4,
      candidate: m.status === 'candidate', samplingDefaults: cfg.sampling_defaults, limitations: m.limitations ?? [],
      links: { modelCard: `${REPO_URL}/blob/main/${m.path}/model-card.md`, release: `${REPO_URL}/releases/tag/${m.release_tag}` },
    });
    console.log(`synced ${m.id} (${total.toLocaleString('en-GB')} bytes in ${manifest.shards.length} shards)`);
    continue;
  }
  const binPath = join(dirname(manifestPath), manifest.weights.file);
  if (!existsSync(binPath)) throw new Error(`Missing ${binPath}`);
  const sha = createHash('sha256').update(readFileSync(binPath)).digest('hex');
  if (sha !== manifest.weights.sha256) throw new Error(`${binPath} does not match its manifest checksum`);
  const dest = join(out, m.id);
  mkdirSync(dest, { recursive: true });
  copyFileSync(manifestPath, join(dest, 'manifest.json'));
  copyFileSync(binPath, join(dest, manifest.weights.file));
  const cfg = JSON.parse(readFileSync(join(repo, m.path, 'config.json'), 'utf8'));
  models.push({
    id: m.id,
    name: m.name,
    generation: m.generation,
    version: m.version,
    parameters: m.parameters,
    summary: m.summary,
    default: Boolean(m.default),
    manifest: `models/${m.id}/manifest.json`,
    weightsBytes: manifest.weights.bytes,
    samplingDefaults: cfg.sampling_defaults,
    limitations: m.limitations ?? [],
    links: {
      modelCard: `${REPO_URL}/blob/main/${m.path}/model-card.md`,
      release: `${REPO_URL}/releases/tag/${m.release_tag}`,
    },
  });
  console.log(`synced ${m.id} (${manifest.weights.bytes.toLocaleString('en-GB')} bytes)`);
}
writeFileSync(join(out, 'registry.json'), JSON.stringify({ models }, null, 1) + '\n');
