import { copyFile, cp, mkdir, mkdtemp, readFile, stat, writeFile, appendFile } from 'node:fs/promises';
import { basename, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const fixtures = {
  supply: new URL('supply.html', import.meta.url),
  venue: new URL('venue.html', import.meta.url),
  course: new URL('course.html', import.meta.url),
  dispatch: new URL('dispatch-desk.html', import.meta.url),
  returns: new URL('returns-desk.html', import.meta.url),
};

export async function prepare(output, scenario = 'dispatch', baseline, previous) {
  if (!Object.hasOwn(fixtures, scenario)) throw new Error(`Unknown scenario: ${scenario}`);
  await mkdir(output);
  const template = await readFile(fixtures[scenario], 'utf8');
  const runs = [];
  const budget = ['dispatch', 'returns'].includes(scenario) ? 12 : 14;
  const groups = { none: null, candidate: new URL('../', import.meta.url) };
  if (baseline) groups.baseline = pathToFileURL(join(baseline, '/'));
  if (previous) groups.previous = pathToFileURL(join(previous, '/'));
  for (const variant of ['seeded', 'control']) {
    for (const [group, source] of Object.entries(groups)) {
      const run = await mkdtemp(join(output, 'desk-'));
      await writeFile(join(run, 'desk.html'), template.replace('__EVAL_VARIANT__', variant));
      await writeFile(join(run, 'browser.json'), JSON.stringify({ step: 0, budget }));
      if (source) {
        const skill = join(run, 'guidance');
        await mkdir(skill);
        await copyFile(new URL('SKILL.md', source), join(skill, 'SKILL.md'));
        for (const directory of ['references', 'assets']) {
          await cp(new URL(directory, source), join(skill, directory), { recursive: true });
        }
      }
      runs.push({ directory: basename(run), variant, group, withSkill: Boolean(source) });
    }
  }
  await writeFile(join(output, 'organizer.json'), JSON.stringify(runs, null, 2) + '\n');
}

export async function drive(run, action, ...args) {
  const arity = { open: 0, observe: 0, click: 1, select: 2, finish: 0 };
  if (Object.hasOwn(arity, action) === false || args.length !== arity[action]) {
    throw new Error('Use open, observe, click BUTTON, select FIELD VALUE, or finish.');
  }
  const statePath = join(run, 'browser.json');
  const state = await readFile(statePath, 'utf8').then(JSON.parse, error => {
    if (error.code === 'ENOENT') return { step: 0 };
    throw error;
  });
  if (action === 'open' && state.space !== undefined) throw new Error('Browser already opened.');
  if (action !== 'open' && state.space === undefined) throw new Error('Run open first.');
  const change = action === 'click' || action === 'select';
  const budget = state.budget ?? 12;
  if (change && state.step >= budget) throw new Error(`Reached the ${budget}-action budget.`);

  const task = action === 'open' ? await createTaskSpace(basename(run)) : await useTaskSpace(state.space);
  if (action === 'finish') {
    await task.finish({ keep: [] });
    console.log('Browser closed.');
    return;
  }
  const page = task.page('p1');
  const [label, value] = args;
  const locator = (role, name) => `loc=role:${role}[name=${JSON.stringify(name)}]`;
  if (action === 'open') await page.goto(pathToFileURL(join(run, 'desk.html')).href);
  if (action === 'click') await page.click(locator('button', label), { label });
  if (action === 'select') await page.selectOption(locator('combobox', label), { label: value });
  const step = state.step + Number(change);
  await writeFile(statePath, JSON.stringify({ space: task.spaceId, step, budget }));

  const errors = [];
  const snapshot = await page.snapshot({ scope: 'full_page' }).catch(error => {
    errors.push(String(error));
    return '';
  });
  const image = join(run, `step-${String(step).padStart(2, '0')}.png`);
  if (action !== 'observe') {
    await page.screenshot({ path: image, fullPage: true }).catch(error => errors.push(String(error)));
  }
  await appendFile(join(run, 'actions.jsonl'),
    JSON.stringify({ step, action, args, snapshot, errors }) + '\n');
  console.log(`Step ${step}/${budget}\n${snapshot}`);
  if (await stat(image).catch(() => null)) console.log(`Screenshot: ${image}`);
  for (const error of errors) console.log(`Evidence error: ${error}`);
}
