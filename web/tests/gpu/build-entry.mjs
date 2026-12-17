// Bundles a test entry (or the engine worker) to one ES module string with rolldown.
import { build } from 'rolldown';

export async function bundle(entry) {
  const out = await build({ input: entry, write: false, output: { format: 'esm' }, logLevel: 'silent' });
  return out.output[0].code;
}
