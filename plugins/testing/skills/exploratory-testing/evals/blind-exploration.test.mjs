import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, stat } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { prepare, drive } from './blind-exploration.mjs';

test('separate guidance and action budgets for legacy and four-way runs', async t => {
  const root = await mkdtemp(join(tmpdir(), 'exploration test '));
  t.after(() => rm(root, { recursive: true, force: true }));
  const skill = fileURLToPath(new URL('../', import.meta.url));
  const config = JSON.parse(await readFile(new URL('holdouts.json', import.meta.url)));
  for (const name of ['returns', ...Object.keys(config)]) {
    const output = join(root, name);
    const extra = name === 'returns' ? [] : [skill, skill];
    await prepare(output, name, ...extra);
    const runs = JSON.parse(await readFile(join(output, 'organizer.json')));
    assert.equal(new Set(runs.map(r => r.directory)).size, name === 'returns' ? 4 : 8);
    for (const { directory, variant, group } of runs) {
      const folder = join(output, directory);
      const state = JSON.parse(await readFile(join(folder, 'browser.json')));
      assert.equal(state.budget, name === 'returns' ? 12 : 14);
      const page = await readFile(join(folder, 'desk.html'), 'utf8');
      assert.ok(page.includes(`'${variant}' === 'seeded'`));
      const entry = join(folder, 'guidance', 'SKILL.md');
      if (group === 'none') await assert.rejects(stat(entry), { code: 'ENOENT' });
      else assert.ok((await stat(entry)).isFile());
      await assert.rejects(drive(folder, 'click', 'x'), /Run open first/);
    }
  }
});
