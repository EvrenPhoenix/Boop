// Copy each available model's browser files from ../models into public/models/,
// and write public/models/registry.json for the app. Run automatically before
// dev, build and test (public/models/ is not committed: models/ is the source).
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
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
for (const m of registry.models) {
  if (m.status !== 'available' || !m.browser_manifest) continue;
  const manifestPath = join(repo, m.browser_manifest);
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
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
