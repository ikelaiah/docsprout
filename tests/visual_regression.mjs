// Render both revisions on one machine so browser and font differences cancel out.
import {execFileSync} from 'node:child_process';
import {mkdir, mkdtemp, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {chromium} from 'playwright';

const repository = fileURLToPath(new URL('../', import.meta.url));
const python = process.env.PYTHON || 'python';
const artifacts = path.join(repository, 'build', 'reader-artifacts', 'visual');

function git(...args) {
  return execFileSync('git', args, {cwd: repository, encoding: 'utf8'}).trim();
}

function build(root, output) {
  execFileSync(python, [
    '-m', 'docsprout', 'build', '--root', path.join(root, 'examples', 'visual-fixtures'),
    '--output', output, '--release', 'preview',
  ], {cwd: path.join(root, 'src'), stdio: 'inherit'});
  return pathToFileURL(path.join(output, 'long-form.html')).href;
}

async function capture(page, url, theme, mode) {
  await page.goto(url);
  await page.selectOption('#visual-theme', theme, {force: true});
  await page.selectOption('#theme-select', mode, {force: true});
  await page.evaluate(async () => {
    await document.fonts.ready;
    window.scrollTo({top: 0, behavior: 'instant'});
  });
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  // Capture the article without the sticky, translucent browser controls.
  return page.locator('main').screenshot({animations: 'disabled', caret: 'hide'});
}

async function samePixels(page, before, after) {
  if (before.equals(after)) return true;
  // Compositing translucent surfaces can round a channel one level either way.
  return page.evaluate(async sources => {
    const [a, b] = await Promise.all(sources.map(async src => {
      const image = new Image();
      image.src = src;
      await image.decode();
      const canvas = document.createElement('canvas');
      canvas.width = image.width;
      canvas.height = image.height;
      const context = canvas.getContext('2d');
      context.drawImage(image, 0, 0);
      return context.getImageData(0, 0, canvas.width, canvas.height);
    }));
    return a.width === b.width && a.height === b.height &&
      a.data.every((value, index) => Math.abs(value - b.data[index]) <= 1);
  }, [before, after].map(image => 'data:image/png;base64,' + image.toString('base64')));
}

if (git('rev-parse', '--is-shallow-repository') === 'true') {
  throw new Error('Visual checks need the theme preview history. Run git fetch --unshallow first.');
}
const baseline = git('log', '-1', '--format=%H', '--', 'docs/assets/theme-previews');
if (!baseline) throw new Error('No committed theme previews found.');
console.log('Comparing with theme previews at ' + baseline);
const workspace = await mkdtemp(path.join(tmpdir(), 'docsprout-visual-'));
let browser;
try {
  const archive = path.join(workspace, 'baseline.zip');
  const source = path.join(workspace, 'source');
  git('archive', '--format=zip', '--output', archive, baseline, 'src', 'examples/visual-fixtures');
  execFileSync(python, ['-m', 'zipfile', '-e', archive, source]);
  const expected = build(source, path.join(workspace, 'expected'));
  const actual = build(repository, path.join(workspace, 'actual'));
  browser = await chromium.launch();
  const changes = [];
  let count = 0;
  for (const width of [360, 1440]) {
    const page = await browser.newPage({viewport: {width, height: 900}, reducedMotion: 'reduce'});
    for (const theme of ['classic', 'paper', 'e-ink', 'glassmorphic']) {
      for (const mode of ['light', 'dark']) {
        const before = await capture(page, expected, theme, mode);
        const after = await capture(page, actual, theme, mode);
        count++;
        if (await samePixels(page, before, after)) continue;
        const name = [theme, mode, width].join('-');
        changes.push(name);
        await mkdir(artifacts, {recursive: true});
        await writeFile(path.join(artifacts, name + '-before.png'), before);
        await writeFile(path.join(artifacts, name + '-after.png'), after);
      }
    }
    await page.close();
  }
  if (changes.length) {
    throw new Error('Visual changes in ' + changes.join(', ') + '. Compare the images in ' + artifacts);
  }
  console.log(count + ' theme comparisons passed.');
} finally {
  await browser?.close();
  await rm(workspace, {recursive: true, force: true, maxRetries: 3});
}
