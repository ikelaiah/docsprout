// Capture the same section of the maintained guide in every built-in style.
import {execFileSync} from 'node:child_process';
import {mkdir, mkdtemp, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {chromium} from 'playwright';

const repository = fileURLToPath(new URL('../', import.meta.url));
const destination = path.join(repository, 'docs/assets/theme-previews');
const workspace = await mkdtemp(path.join(tmpdir(), 'docsprout-previews-'));
const site = path.join(workspace, 'site');
const width = 360;

async function capture(page, style, mode) {
  // The phone layout tucks these native controls inside the Display menu.
  await page.selectOption('#visual-theme', style, {force: true});
  await page.selectOption('#theme-select', mode, {force: true});
  const heading = page.locator('main #scale-a-map');
  const table = page.locator('#scale-a-map + p + pre + .admonition + .table-scroll');
  await heading.evaluate(element => window.scrollBy({top: element.getBoundingClientRect().top - 180, behavior: 'instant'}));
  await page.waitForSelector('.site-header.is-compact');
  const top = Math.floor((await heading.boundingBox()).y) - 20;
  const end = await table.boundingBox();
  const bottom = Math.ceil(end.y + end.height) + 20;
  if (top < 60 || bottom > page.viewportSize().height) {
    throw new Error(`The sample no longer fits in the capture area for ${style} in ${mode} mode`);
  }
  return page.screenshot({clip: {x: 0, y: top, width, height: bottom - top}, animations: 'disabled'});
}

let browser;
try {
  execFileSync(process.env.PYTHON || 'python', [
    '-m', 'docsprout', 'build', '--root', path.join(repository, 'examples/visual-fixtures'), '--output', site,
  ], {cwd: path.join(repository, 'src'), stdio: 'inherit'});
  browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: {width, height: 1400}, deviceScaleFactor: 2, reducedMotion: 'reduce',
  });
  await page.goto(pathToFileURL(path.join(site, 'long-form.html')).href);
  const styles = await page.locator('#visual-theme option').evaluateAll(options => options.map(option => option.value));
  const images = new Map();
  for (const style of styles) {
    for (const mode of ['light', 'dark']) {
      images.set(`${style}-${mode}.png`, await capture(page, style, mode));
    }
  }
  await mkdir(destination, {recursive: true});
  for (const [name, image] of images) await writeFile(path.join(destination, name), image);
  console.log(`Saved ${images.size} previews to ${destination}`);
} finally {
  await browser?.close();
  await rm(workspace, {recursive: true, force: true, maxRetries: 3});
}
