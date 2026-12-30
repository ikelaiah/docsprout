// End-to-end reader checks. Run with `npm run test:browser` after installing
// Playwright's Chromium, Firefox and WebKit browsers (see CONTRIBUTING.md).
import assert from 'node:assert/strict';
import {execFileSync, spawn, spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {createReadStream} from 'node:fs';
import {mkdir, mkdtemp, readFile, realpath, rm, stat, writeFile} from 'node:fs/promises';
import {createServer} from 'node:http';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {chromium, firefox, webkit} from 'playwright';

const repository = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const artifactsDirectory = path.join(repository, 'build', 'reader-artifacts');
const mountPath = '/preview/';
const browsers = {chromium, firefox, webkit};
const requestedBrowser = process.env.DOCSPROUT_BROWSER
  || process.argv.find(argument => argument.startsWith('--browser='))?.split('=')[1];
const results = [];
let failure;
const mimeTypes = new Map([
  ['.css', 'text/css; charset=utf-8'], ['.html', 'text/html; charset=utf-8'],
  ['.ico', 'image/x-icon'], ['.js', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'], ['.jpg', 'image/jpeg'],
  ['.jpeg', 'image/jpeg'], ['.png', 'image/png'],
  ['.webp', 'image/webp'], ['.woff', 'font/woff'], ['.woff2', 'font/woff2'],
  ['.svg', 'image/svg+xml'],
]);

function pythonEnvironment() {
  const pythonPath = path.join(repository, 'src');
  const environment = {...process.env};
  environment.PYTHONPATH = environment.PYTHONPATH
    ? `${pythonPath}${path.delimiter}${environment.PYTHONPATH}`
    : pythonPath;
  return environment;
}

async function buildSite() {
  const result = spawnSync(process.env.PYTHON || 'python', [
    '-m', 'docsprout', 'build', '--output', siteDirectory, '--release', 'browser-test',
  ], {cwd: repository, env: pythonEnvironment(), encoding: 'utf8', timeout: 120_000});
  const output = [result.stdout, result.stderr].filter(Boolean).join('\n');
  await writeFile(path.join(artifactsDirectory, 'build.log'), `${output}\n`, 'utf8');
  if (result.error) throw new Error(`Site build failed: ${result.error.message}\n${output}`);
  if (result.status !== 0) throw new Error(`Site build exited with ${result.status}:\n${output}`);
  if (result.stdout) process.stdout.write(result.stdout);
  // Exercise release switching without requiring Git history in browser CI.
  execFileSync(process.env.PYTHON || 'python', ['-c', `
import sys
from pathlib import Path
from docsprout.build import build_site
build_site(root=Path.cwd(), output=Path(sys.argv[1]), release="1.0.0",
           versions=(("1.0.0", "1.0.0/index.html"), ("older", "older/index.html")))
`, path.join(siteDirectory, '1.0.0')], {cwd: repository, env: pythonEnvironment(), timeout: 120_000});
  const old = path.join(siteDirectory, 'older');
  await mkdir(path.join(old, 'assets'), {recursive:true});
  await writeFile(path.join(old, 'assets/routes.js'), 'document.currentScript.routes={"configuration.html":["reading-width"]};');
  for (const name of ['index', 'configuration']) await writeFile(path.join(old, name + '.html'), '<!doctype html><title>Older</title><p>Earlier guide</p>');
}

async function serveSite() {
  const trustedRoot = await realpath(siteDirectory);
  const server = createServer(async (request, response) => {
    try {
      if (!['GET', 'HEAD'].includes(request.method)) {
        response.writeHead(405, {Allow: 'GET, HEAD'}).end();
        return;
      }
      const requestUrl = new URL(request.url, 'http://localhost');
      if (requestUrl.pathname === mountPath.slice(0, -1)) {
        response.writeHead(308, {Location: mountPath}).end();
        return;
      }
      if (!requestUrl.pathname.startsWith(mountPath)) {
        response.writeHead(404).end();
        return;
      }
      const relativePath = decodeURIComponent(requestUrl.pathname.slice(mountPath.length));
      const candidate = path.resolve(trustedRoot, relativePath || 'index.html');
      const resolvedPath = await realpath(candidate);
      const relativeToRoot = path.relative(trustedRoot, resolvedPath);
      if (relativeToRoot === '..' || relativeToRoot.startsWith(`..${path.sep}`) || path.isAbsolute(relativeToRoot)) {
        response.writeHead(404).end();
        return;
      }
      const info = await stat(resolvedPath);
      if (!info.isFile()) {
        response.writeHead(404).end();
        return;
      }
      response.writeHead(200, {
        'Content-Length': info.size,
        'Content-Type': mimeTypes.get(path.extname(resolvedPath).toLowerCase()) || 'application/octet-stream',
        'X-Content-Type-Options': 'nosniff',
      });
      if (request.method === 'HEAD') response.end();
      else createReadStream(resolvedPath).pipe(response);
    } catch {
      response.writeHead(404).end();
    }
  });
  try {
    await withTimeout(new Promise((resolve, reject) => {
      server.once('error', reject);
      server.listen(0, '127.0.0.1', resolve);
    }), 'Local server startup readiness');
  } catch (error) {
    await new Promise(resolve => server.close(() => resolve()));
    throw error;
  }
  const address = server.address();
  return {server, baseUrl: `http://127.0.0.1:${address.port}${mountPath}`};
}

function withTimeout(promise, description, timeoutMs = 10_000) {
  let timeout;
  const timedOut = new Promise((_, reject) => {
    timeout = setTimeout(() => reject(new Error(`${description} timed out after ${timeoutMs}ms`)), timeoutMs);
  });
  return Promise.race([promise, timedOut]).finally(() => clearTimeout(timeout));
}

async function openPage(browser, baseUrl, recordErrors) {
  const context = await browser.newContext({viewport: {width: 1440, height: 1000}});
  const page = await context.newPage();
  page.setDefaultTimeout(10_000);
  page.setDefaultNavigationTimeout(10_000);
  page.on('pageerror', error => recordErrors.push(error.message));
  page.on('console', message => {
    if (message.type() === 'error' || message.type() === 'warning') recordErrors.push(message.text());
  });
  const response = await page.goto(new URL('architecture.html', baseUrl).href, {waitUntil: 'load'});
  assert.equal(response.status(), 200, 'architecture page loads');
  return {context, page};
}

async function checkSearch(browser, baseUrl, assertClean) {
  const errors = [];
  const {context, page} = await openPage(browser, baseUrl, errors);
  try {
    const search = page.getByRole('searchbox', {name: 'Search documentation, commands, and versions'});
    const results = page.locator('#search-results');
    assert.equal(await search.getAttribute('aria-expanded'), 'false');
    await page.keyboard.press('/');
    assert.equal(await search.evaluate(element => document.activeElement === element), true, 'Slash focuses search');
    await search.fill('no-such-docsprout-page');
    await results.getByText(/Try a shorter search/).waitFor();
    await search.focus();
    for (const [query, target] of [
      ['reading width', 'configuration.html#reading-width'],
      ['footer links', 'configuration.html#footer-links'],
      ['search is unavailable', 'troubleshooting.html#search-says-search-is-unavailable'],
      ['generated route collision', 'troubleshooting.html#generated-route-collision'],
    ]) {
      await search.fill(query);
      const best = results.locator('a').first();
      await best.waitFor();
      assert.equal(await best.evaluate(link => link.href), new URL(target, baseUrl).href, query);
    }
    await search.fill('architecture');
    await results.getByRole('link', {name: /Architecture/}).first().waitFor();
    assert.equal(await search.getAttribute('aria-expanded'), 'true', 'Search announces its open state');

    await search.press('Escape');
    assert.equal(await results.isVisible(), false, 'Escape closes results');
    assert.equal(await search.inputValue(), 'architecture', 'Escape preserves the query');
    await search.press('Enter');
    assert.match(page.url(), /architecture\.html$/, 'Enter must not open hidden results');

    await search.press('ArrowDown');
    const firstResult = results.getByRole('link', {name: /Architecture/}).first();
    assert.equal(await firstResult.evaluate(element => document.activeElement === element), true, 'ArrowDown focuses results');
    await page.keyboard.press('End');
    assert.equal(await page.evaluate(() => document.activeElement === [...document.querySelectorAll('#search-results a')].at(-1)), true);
    await page.keyboard.press('Home');
    await page.keyboard.press('Escape');
    assert.equal(await results.isVisible(), false);

    await page.goto(new URL('reference/commands.html', baseUrl).href, {waitUntil: 'load'});
    await page.getByRole('searchbox', {name: 'Search documentation, commands, and versions'}).fill('architecture');
    const nestedResult = page.locator('#search-results').getByRole('link', {name: /Architecture/}).first();
    await nestedResult.waitFor();
    assert.equal(
      new URL(await nestedResult.getAttribute('href'), page.url()).href,
      new URL('architecture.html', baseUrl).href,
      'Result resolves relative to its index',
    );
    await nestedResult.click();
    await page.waitForLoadState('load');
    assert.equal(page.url(), new URL('architecture.html', baseUrl).href, 'Nested result remains in the prefixed site');

    const versionPage = new URL('1.0.0/configuration.html', baseUrl);
    await page.goto(versionPage.href);
    const versionLabel = page.locator('.mobile-version');
    assert.equal(await versionLabel.isVisible(), false);
    await page.setViewportSize({width: 320, height: 740});
    assert.equal(await versionLabel.textContent(), 'Version 1.0.0');
    assert(await versionLabel.isVisible());
    await page.evaluate(() => window.scrollTo({top: 500, behavior: 'instant'}));
    await page.waitForSelector('.site-header.is-compact');
    assert(await versionLabel.isVisible());
    assert.equal(await page.locator('.search-control kbd').isVisible(), false);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 320);
    await page.setViewportSize({width: 1366, height: 820});
    for (const [route, heading, expected] of [
      ['configuration.html', 'reading-width', 'configuration.html#reading-width'],
      ['configuration.html', 'footer-links', 'configuration.html?missing=section'],
      ['removed.html', 'reading-width', 'index.html?missing=page'],
    ]) {
      await page.goto(versionPage.href + '#' + heading);
      await page.locator('#version-select').evaluate((select, value) => { select.dataset.route=value; }, route);
      await page.selectOption('#version-select', '../older/index.html');
      await page.waitForURL(new URL('older/'+expected, baseUrl).href);
    }
    await page.waitForLoadState('networkidle');
    await page.goto('about:blank');
    // WebKit's offline mode can block file: itself. Reject network access
    // explicitly and fail if the standalone site even attempts a request.
    await context.route(/^https?:/, route => {
      errors.push(route.request().url());
      return route.abort();
    });
    const local = pathToFileURL(path.join(siteDirectory, 'reference', 'commands.html'));
    await page.goto(local.href);
    await search.fill('reading width');
    const offline = results.locator('a').first();
    await offline.waitFor({timeout: 5000});
    await offline.click();
    await page.waitForLoadState('load');
    assert.equal(page.url(), new URL('../configuration.html#reading-width', local).href);
    await page.goto(new URL('../markdown-showcase.html', local).href);
    const sample = page.locator('pre[data-file="hello.pas"]');
    assert.equal(await sample.locator('.marked').count(), 2);
    assert.equal(await sample.locator('code').textContent(), "program Hello;\nbegin\n  WriteLn('Hello');\nend.");
    await page.locator('.flow button').click();
    const graph = page.locator('dialog svg');
    assert.equal(await graph.locator('rect').count(), 4);
    assert.ok((await graph.boundingBox()).width > 100);
    await page.keyboard.press('Escape');
    await assertClean(errors, 'normal search');
    return 'keyboard dismissal, query retention, nested route and hosting prefix passed';
  } finally {
    await context.close();
  }
}

async function checkIndexStates(browser, baseUrl) {
  const consoleErrors = [];
  const javascriptErrors = [];
  const {context, page} = await openPage(browser, baseUrl, consoleErrors);
  page.on('pageerror', error => javascriptErrors.push(error.message));
  try {
    let releaseResponse;
    let intercepted;
    const responsePaused = new Promise(resolve => { intercepted = resolve; });
    const responseBarrier = new Promise(resolve => { releaseResponse = resolve; });
    await page.route('**/search-index.json', async route => {
      intercepted();
      await responseBarrier;
      await route.continue();
    });
    await page.reload({waitUntil: 'load'});
    const search = page.getByRole('searchbox', {name: 'Search documentation, commands, and versions'});
    const results = page.locator('#search-results');
    await search.fill('architecture');
    await assert.doesNotReject(() => results.getByText('Loading search…').waitFor());
    await withTimeout(responsePaused, 'Search index request readiness');
    await search.press('Escape');
    const pendingIndex = page.waitForResponse(new URL('search-index.json', baseUrl).href);
    releaseResponse();
    await (await pendingIndex).finished();
    assert.equal(await results.isVisible(), false, 'A late index response respects dismissal');
    await search.press('ArrowDown');
    await results.getByRole('link').first().waitFor();
    assert.equal(await results.isVisible(), true, 'ArrowDown reopens loaded results');
    await page.unroute('**/search-index.json');

    const cases = [
      {name: 'HTTP error', response: {status: 503, contentType: 'application/json', body: '{}'}, expected: 'Search is unavailable'},
      {name: 'malformed JSON', response: {status: 200, contentType: 'application/json', body: '{'}, expected: 'Search is unavailable'},
      {name: 'malformed entry', response: {status: 200, contentType: 'application/json', body: '{"entries":[{}]}'}, expected: 'Search is unavailable'},
      {name: 'empty index', response: {status: 200, contentType: 'application/json', body: '{"schema_version":1,"entries":[]}'}, expected: 'No pages match'},
      {name: 'legacy index', response: {status: 200, contentType: 'application/json', body: '[{"title":"Architecture","section":"Guide","text":"architecture","url":"architecture.html"}]'}, expected: 'Architecture'},
    ];
    for (const testCase of cases) {
      await page.route('**/search-index.json', route => route.fulfill(testCase.response));
      const [indexResponse] = await Promise.all([
        page.waitForResponse(new URL('search-index.json', baseUrl).href),
        page.goto(new URL('architecture.html', baseUrl).href, {waitUntil: 'load'}),
      ]);
      assert.equal(indexResponse.status(), testCase.response.status, testCase.name);
      const indexSearch = page.getByRole('searchbox', {name: 'Search documentation, commands, and versions'});
      await indexSearch.fill('architecture');
      await page.locator('#search-results').getByText(testCase.expected, {exact: false}).first().waitFor();
      await page.unroute('**/search-index.json');
    }
    assert.deepEqual(javascriptErrors, [], 'Search fallback states do not cause JavaScript exceptions');
    // Firefox can deliver the 503 to fetch without logging a console error.
    assert(consoleErrors.length <= 1, 'At most the deliberately failed request reaches the console');
    for (const message of consoleErrors) assert.match(message, /503|Service Unavailable/);
    return 'delayed response, HTTP/JSON/entry failures, empty and legacy indexes passed';
  } finally {
    await context.close();
  }
}

async function checkAccessibilityAndLayouts(browser, browserName, baseUrl, browserVersion) {
  const errors = [];
  const {context, page} = await openPage(browser, baseUrl, errors);
  try {
    const enlarge = page.locator('.figure-open').first();
    await enlarge.focus();
    await page.keyboard.press('Enter');
    const viewer = page.getByRole('dialog', {name: 'Image viewer'});
    await viewer.waitFor();
    assert.match(await viewer.locator('figcaption').innerText(), /quick-start/);
    await page.keyboard.press('+');
    assert.equal(await viewer.locator('output').innerText(), '150%');
    await page.keyboard.press('Escape');
    await viewer.waitFor({state:'hidden'});
    assert(await enlarge.evaluate(button => button === document.activeElement));
    const headingLevels = await page.locator('main :is(h1, h2, h3, h4, h5, h6)')
      .evaluateAll(headings => headings.map(heading => Number(heading.tagName.slice(1))));
    assert.equal(headingLevels[0], 1, 'Main content starts with an h1');
    assert.equal(headingLevels.filter(level => level === 1).length, 1, 'Page has one main heading');
    for (let index = 1; index < headingLevels.length; index++) {
      assert(headingLevels[index] <= headingLevels[index - 1] + 1, 'Heading levels do not skip a level');
    }
    assert.equal(await page.locator('main img').evaluateAll(images => images.every(image => image.alt.trim())), true, 'Images have descriptions');
    assert.equal(await page.locator('#search-results').getAttribute('aria-live'), 'polite');
    assert.equal(await page.getByRole('link', {name: 'Skip to content'}).count(), 1, 'Skip link has an accessible name');
    const style = page.getByRole('combobox', {name: 'Documentation visual theme'});
    const mode = page.getByRole('combobox', {name: 'Colour theme'});
    const version = page.getByRole('combobox', {name: 'Documentation version'});
    assert.equal(await style.count(), 1);
    assert.equal(await mode.count(), 1);
    assert.equal(await version.count(), 0, 'Single-release builds omit the version picker');
    const inlineOutline = page.locator('.inline-toc');
    const inlineSummary = inlineOutline.locator(':scope > summary');
    await style.focus();
    await page.keyboard.press('ArrowDown');
    assert.equal(await style.inputValue(), 'paper', 'Style control works with ArrowDown');
    await page.keyboard.press('Home');
    assert.equal(await style.inputValue(), 'classic', 'Style control works with Home');
    await mode.focus();
    await page.keyboard.press('End');
    assert.equal(await mode.inputValue(), 'dark', 'Colour mode works with End');
    await page.keyboard.press('Home');
    assert.equal(await mode.inputValue(), 'system', 'Colour mode works with Home');
    await page.goto(new URL('architecture.html', baseUrl).href, {waitUntil: 'load'});

    const initialFocus = await page.evaluate(() => ({tag: document.activeElement.tagName, id: document.activeElement.id}));
    await page.keyboard.press('Tab');
    const firstFocus = await page.evaluate(() => ({
      tag: document.activeElement.tagName,
      id: document.activeElement.id,
      className: typeof document.activeElement.className === 'string' ? document.activeElement.className : '',
    }));
    assert(firstFocus.className.split(/\s+/).includes('skip-link'), `First Tab should reach skip link from ${JSON.stringify(initialFocus)}; got ${JSON.stringify(firstFocus)}`);
    assert.notEqual(await page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle), 'none', 'Skip link focus is visible');
    await page.keyboard.press('Enter');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'content', 'Skip link moves focus to article');
    await page.keyboard.press('Tab');
    const firstControl = await page.evaluate(() => ({tag: document.activeElement.tagName, id: document.activeElement.id}));
    assert(
      ['A', 'BUTTON', 'INPUT', 'SELECT', 'SUMMARY', 'BODY'].includes(firstControl.tag),
      `Tab leaves the article or advances to a control; got ${JSON.stringify(firstControl)}`,
    );

    const mobileNavigation = page.locator('.mobile-nav');
    const display = page.getByRole('button', {name: 'Display', exact: true});
    for (const width of [320, 768, 1024, 1440]) {
      await page.setViewportSize({width, height: 1000});
      for (const theme of ['classic', 'paper', 'e-ink', 'glassmorphic']) {
        for (const mode of ['light', 'dark']) {
          // Start each layout with a fresh scroll anchor. Reusing a scrolled
          // document through 32 reflows causes Firefox to disable anchoring.
          await page.goto(new URL('architecture.html', baseUrl).href);
          await page.emulateMedia({colorScheme: mode});
          if (width <= 768) {
            assert.equal(await display.getAttribute('aria-expanded'), 'false');
            await display.click();
            assert.equal(await display.getAttribute('aria-expanded'), 'true');
          }
          await page.locator('#visual-theme').selectOption(theme);
          await page.locator('#theme-select').selectOption(mode);
          if (width <= 768) {
            await page.locator('#theme-select').press('Escape');
            assert.equal(await display.getAttribute('aria-expanded'), 'false');
            assert(await display.evaluate(button => button === document.activeElement), 'Escape returns focus to Display');
          }
          const diagram = page.locator('main img[src$="build-pipeline.svg"]');
          await diagram.scrollIntoViewIfNeeded();
          await page.waitForFunction(() => {
            const image = document.querySelector('main img[src$="build-pipeline.svg"]');
            return image?.complete && image.naturalWidth > 0;
          });
          const observed = await page.evaluate(() => ({
            width: innerWidth,
            overflow: document.documentElement.scrollWidth > innerWidth,
            theme: document.documentElement.dataset.visualTheme,
            mode: document.documentElement.dataset.theme,
          }));
          assert.equal(observed.overflow, false, `${browserName}/${width}/${theme}/${mode}: horizontal overflow`);
          assert.equal(observed.theme, theme);
          assert.equal(observed.mode, mode);
          assert(await diagram.evaluate(image => image.complete && image.naturalWidth > 0), `${browserName}: diagram loads`);
          const measuredWidth = await diagram.evaluate(image => image.getBoundingClientRect().width);
          assert(measuredWidth <= width, `${browserName}/${width}: diagram fits the viewport`);
          if (width <= 1024) {
            assert.equal((await inlineSummary.textContent()).trim(), 'On this page', 'Inline outline has a visible name');
            await inlineSummary.focus();
            await page.keyboard.press('Enter');
            assert.equal(await inlineOutline.evaluate(outline => outline.open), true, `${browserName}/${width}: keyboard opens the page outline`);
            await page.keyboard.press('Enter');
            assert.equal(await inlineOutline.evaluate(outline => outline.open), false, `${browserName}/${width}: keyboard closes the page outline`);
          }
          assert.equal(await inlineOutline.evaluate(outline => outline.open), false, 'Scrolling preserves closed outline');
          results.push({browser: browserName, version: browserVersion, width, theme, mode, passed: true});
          if ([320, 1440].includes(width) && ['classic', 'paper'].includes(theme)) {
            const imageName = `${browserName}-${width}-${theme}-${mode}.png`;
            await page.screenshot({path: path.join(artifactsDirectory, imageName), fullPage: true});
          }
          if ([320, 1440].includes(width) && theme === 'classic' && mode === 'light') {
            await diagram.screenshot({path: path.join(artifactsDirectory, `${browserName}-diagram-${width}.png`)});
          }
        }
      }
      if (width <= 768) {
        const summary = mobileNavigation.locator(':scope > summary');
        assert.equal((await summary.textContent()).trim(), 'Browse documentation', 'Mobile navigation has a visible name');
        await summary.focus();
        await page.keyboard.press('Enter');
        assert.equal(await mobileNavigation.evaluate(details => details.open), true, `${browserName}/${width}: keyboard opens navigation`);
        await page.keyboard.press('Enter');
        assert.equal(await mobileNavigation.evaluate(details => details.open), false, `${browserName}/${width}: keyboard closes navigation`);
      }
    }
    await page.setViewportSize({width: 1366, height: 820});
    await page.goto(baseUrl);
    await page.locator('#visual-theme').selectOption('glassmorphic');
    const sidebar = page.locator('.sidebar');
    assert(await sidebar.evaluate(nav => nav.scrollHeight <= nav.clientHeight),
      'Glassmorphic navigation fits the desktop sidebar');
    for (const panel of [sidebar, page.locator('.toc')]) {
      assert.equal(await panel.evaluate(element => getComputedStyle(element).boxShadow), 'none',
        'Glassmorphic navigation panels have no drop shadow');
    }
    const feature = page.locator('.capability-strip li').first();
    for (const theme of ['paper', 'e-ink', 'glassmorphic', 'classic']) {
      await page.locator('#visual-theme').selectOption(theme);
      assert(await feature.evaluate(item =>
        item.querySelector('.card-icon').getBoundingClientRect().right <= item.querySelector('strong').getBoundingClientRect().left),
        `${theme} places the icon beside the feature title`);
    }
    assert(await page.locator('.hero').evaluate(hero => {
      const style = getComputedStyle(hero);
      return style.borderTop === style.borderBottom && !style.boxShadow.includes('inset');
    }), 'Classic uses an even hero outline without an accent stripe');
    await page.setViewportSize({width: 820, height: 1024});
    assert(await page.locator('.brand > span').evaluate(label => label.scrollWidth <= label.clientWidth),
      'Classic leaves room for the project name beside search on tablets');
    await page.setViewportSize({width: 320, height: 760});
    assert.equal(await page.locator('#search').getAttribute('placeholder'), 'Search docs');
    const existing = page.locator('.hero a[href="existing-repository.html"]');
    assert.ok((await existing.boundingBox()).y < 760, 'Existing projects are in the first viewport');
    await page.goto(new URL('beginners-guide.html', baseUrl).href);
    const shell = page.locator('main pre.language-bash').first();
    assert.equal(await page.getByRole('link', {name: 'check the preview address and port'}).getAttribute('href'),
      'troubleshooting.html#local-preview');
    const outline = page.locator('main .inline-toc');
    const outlineHeight = (await outline.boundingBox()).height;
    assert(outlineHeight >= 44 && outlineHeight <= 56, 'Collapsed outline is compact and easy to tap');
    const classicWidth = (await shell.boundingBox()).width;
    for (const [mode, colour] of [['light', 'rgb(245, 247, 250)'], ['dark', 'rgb(16, 19, 27)']]) {
      await page.locator('#theme-select').selectOption(mode, {force: true});
      assert.equal(await shell.evaluate(element => getComputedStyle(element).backgroundColor), colour);
    }
    await page.locator('#visual-theme').selectOption('paper', {force: true});
    assert.equal((await shell.boundingBox()).width, classicWidth, 'Paper keeps the full phone code width');
    await page.locator('#visual-theme').selectOption('e-ink', {force: true});
    for (const [mode, colour] of [['light', 'rgb(245, 245, 243)'], ['dark', 'rgb(5, 5, 5)']]) {
      await page.locator('#theme-select').selectOption(mode, {force: true});
      assert.equal(await shell.evaluate(block => getComputedStyle(block).backgroundColor), colour,
        `E-ink code background in ${mode} mode`);
    }
    await page.locator('#visual-theme').selectOption('glassmorphic', {force: true});
    assert.ok((await shell.locator('.copy-code').boundingBox()).height >= 44, 'Phone copy target is at least 44px tall');
    assert.equal(await shell.evaluate(block => block.scrollWidth <= block.clientWidth), true,
      'Installation commands wrap without horizontal scrolling');
    assert.equal(await shell.locator('.code-dots').count(), 0);
    const source = await shell.locator('code').textContent();
    assert.match(source, /\.zip"\ndocsprout init\ndocsprout serve$/);
    await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {
      value: {writeText: async text => { window.copiedCode = text; }},
    }));
    await shell.locator('.copy-code').click();
    assert.equal(await page.evaluate(() => window.copiedCode), source, 'Soft wrapping preserves clipboard text');
    await page.goto(new URL('markdown-showcase.html', baseUrl).href);
    const code = page.getByRole('region', {name: 'Scrollable code'}).first();
    await code.focus();
    const copy = code.locator('.copy-code');
    const start = (await copy.boundingBox()).x;
    await page.keyboard.press('ArrowRight');
    await page.waitForFunction(() => document.activeElement.scrollLeft > 0);
    assert.ok(Math.abs((await copy.boundingBox()).x - start) < 2, 'Copy stays visible while code scrolls');
    const callout = page.locator('main .admonition').first();
    // Measure both edges in one frame while the browser scrolls the focused code into view.
    const gap = await callout.evaluate(element =>
      element.querySelector('p').getBoundingClientRect().top - element.querySelector('strong').getBoundingClientRect().bottom);
    assert.ok(gap >= 0, 'Mobile callout text uses its own row');
    await context.clearCookies();
    await page.emulateMedia({media: 'print'});
    assert.equal(await page.locator('main .code-dots').first().isVisible(), false, 'Print omits decoration');
    assert.equal(await page.locator('main .code-bar').first().evaluate(bar => getComputedStyle(bar).position), 'static');
    assert.equal(await page.locator('.toc').isVisible(), false, 'Print hides screen navigation');
    assert.equal(await page.locator('main h2').first().evaluate(h => getComputedStyle(h).breakAfter), 'avoid');
    assert.equal(await page.locator('main p').first().evaluate(p => getComputedStyle(p).color), 'rgb(0, 0, 0)');
    await assertClean(errors, `${browserName} layout matrix`);
    return 'accessible structure, focus order, disclosure and 32 responsive theme cases passed';
  } finally {
    await context.close();
  }
}

async function checkThemeGuide(browser, browserName, baseUrl) {
  const page = await browser.newPage({viewport: {width: 1440, height: 1900}, colorScheme: 'dark'});
  const gallery = page.locator('main ul:has(a[href*="/theme-previews/"])');
  const previews = page.locator('main a[href*="/theme-previews/"]:visible');
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    await page.goto(new URL('themes.html', baseUrl).href);
    const styles = await page.locator('#visual-theme option').evaluateAll(options => options.map(option => option.value));
    async function checkMode(mode) {
      assert.equal(await previews.count(), styles.length);
      for (const style of styles) {
        const name = `${style}-${mode}.png`;
        const link = previews.and(page.locator(`a[href$="/${name}"]`));
        const image = link.locator('img');
        assert.equal(await link.getAttribute('href'), await image.getAttribute('src'));
        assert.ok(await image.evaluate(img => img.complete && img.naturalWidth > 0 && img.alt.length > 0), name);
      }
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    }
    await checkMode('dark');
    await page.locator('#theme-select').selectOption('light');
    await checkMode('light');
    const first = await previews.first().boundingBox();
    const second = await previews.nth(1).boundingBox();
    assert.ok(second.x >= first.x + first.width, 'Desktop shows neighbouring styles side by side');
    await gallery.screenshot({path: path.join(artifactsDirectory, `${browserName}-themes-light.png`)});
    await page.emulateMedia({colorScheme: 'light'});
    await page.locator('#theme-select').selectOption('dark');
    await checkMode('dark');
    await gallery.screenshot({path: path.join(artifactsDirectory, `${browserName}-themes-dark.png`)});
    await page.locator('#visual-theme').selectOption('paper');
    await page.setViewportSize({width: 320, height: 780});
    await checkMode('dark');
    assert.ok((await previews.nth(1).boundingBox()).y > (await previews.first().boundingBox()).y);
    const oneLine = await page.locator('main li > strong').filter({hasText: 'Glassmorphic'}).evaluate(
      label => label.offsetHeight <= Math.ceil(parseFloat(getComputedStyle(label).lineHeight)),
    );
    assert.ok(oneLine, 'The Glassmorphic name fits beside its setting on a narrow screen');
    await previews.first().scrollIntoViewIfNeeded();
    await page.screenshot({path: path.join(artifactsDirectory, `${browserName}-theme-phone.png`)});
    await page.emulateMedia({media: 'print'});
    await checkMode('light');
    await page.emulateMedia({media: 'screen'});
    await previews.first().focus();
    await page.keyboard.press('Enter');
    await page.waitForURL('**/assets/content/assets/theme-previews/classic-dark.png');
    await assertClean(errors, 'Theme guide');
    return 'theme preview links, mode switching, responsive layout and print passed';
  } finally {
    await page.close();
  }
}

async function checkLivePreview(browser, browserName) {
  const root = path.join(workspace, browserName);
  const docs = path.join(root, 'docs');
  const source = path.join(docs, 'guides', 'writing.md');
  const paragraphs = 'Keep reading the guide.\n\n'.repeat(35);
  // An ordinary heading must not collide with the preview's error notice.
  const guide = `# Writing\n\n## DocSprout preview error\n\n${paragraphs}## Editing\n\nOriginal sentence.\n\n${paragraphs}`;
  const page = await browser.newPage({viewport: {width: 390, height: 800}, reducedMotion: 'reduce'});
  page.setDefaultTimeout(12_000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  let preview;
  try {
    await mkdir(path.dirname(source), {recursive: true});
    await writeFile(path.join(docs, 'docsprout.json'), JSON.stringify({schema_version: 1, project: {name: 'Handbook'}}));
    await writeFile(path.join(docs, 'layout.md'),
      'Layout-Version: 1\nHome: index.md\nUnlisted: exclude\n\n# Guides\n- [Home](index.md)\n- [Writing](guides/writing.md)\n');
    await writeFile(path.join(docs, 'index.md'), '# Handbook\n');
    await writeFile(source, guide);
    const probe = createServer();
    probe.listen(0, '127.0.0.1');
    await once(probe, 'listening');
    const {port} = probe.address();
    await new Promise(resolve => probe.close(resolve));
    preview = spawn(process.env.PYTHON || 'python', [
      '-u', '-m', 'docsprout', 'serve', '--root', root, '--port', String(port),
    ], {env: pythonEnvironment(), stdio: ['ignore', 'pipe', 'inherit']});
    await withTimeout(new Promise((resolve, reject) => {
      preview.once('error', reject);
      preview.once('exit', code => reject(new Error(`Preview exited with ${code}`)));
      let output = '';
      preview.stdout.on('data', chunk => {
        output += chunk;
        if (output.includes('Serving documentation at')) resolve();
      });
    }), 'Preview startup', 30_000);
    const url = `http://127.0.0.1:${port}/guides/writing.html?mode=test#editing`;
    await page.goto(url);
    assert.equal(await page.locator('#docsprout-preview-error').count(), 1, 'The heading owns its anchor');
    const heading = page.locator('main #editing');
    await page.waitForSelector('.site-header.is-compact');
    await heading.evaluate(element => window.scrollBy({top: element.getBoundingClientRect().top - 95, behavior: 'instant'}));
    const before = (await heading.boundingBox()).y;
    const edited = guide.replace('Original sentence.', 'Saved sentence.').replace('## Editing', 'Extra paragraph.\n\n## Editing');
    await writeFile(source, edited);
    await page.getByText('Saved sentence.', {exact: true}).waitFor();
    await page.waitForFunction(y => Math.abs(document.getElementById('editing').getBoundingClientRect().top - y) < 3, before);
    assert.equal(page.url(), url);
    await writeFile(source, edited + '[Missing](missing.md)\n');
    const alert = page.getByRole('alert').filter({hasText: 'missing.md'});
    await alert.waitFor();
    assert.match(await alert.innerText(), /docs\/guides\/writing\.md/);
    assert.ok(Math.abs((await heading.boundingBox()).y - before) < 3, 'A failed build preserves the reading position');
    assert.ok(await page.getByText('Saved sentence.', {exact: true}).isVisible());
    await page.screenshot({path: path.join(artifactsDirectory, `${browserName}-preview-error.png`)});
    await page.getByRole('button', {name: 'Dismiss', exact: true}).click();
    await alert.waitFor({state: 'hidden'});
    await writeFile(source, edited + '[Another link](another.md)\n');
    await page.getByRole('alert').filter({hasText: 'another.md'}).waitFor();
    await writeFile(source, edited.replace('Saved sentence.', 'Corrected sentence.'));
    await page.getByText('Corrected sentence.', {exact: true}).waitFor();
    await page.waitForLoadState('load');
    await page.waitForResponse('**/.docsprout-preview');
    assert.equal(await page.getByRole('alert').count(), 0);
    await writeFile(path.join(docs, 'guides', 'install.md'), '# Install\n');
    const panel = page.locator('.docsprout-preview-page');
    await panel.waitFor();
    const entry = await panel.locator('code').textContent();
    assert.equal(entry, '- [Install](guides/install.md)');
    await panel.getByRole('button', {name: 'Copy entry'}).click();
    await panel.getByRole('button', {name: /Copied|Copy command/}).waitFor();
    const layout = path.join(docs, 'layout.md');
    await writeFile(layout, await readFile(layout, 'utf8') + entry + '\n');
    const installed = page.locator('nav a[href$="install.html"]').first();
    await installed.waitFor({state: 'attached'});
    assert.equal((await installed.textContent()).trim(), 'Install');
    assert.equal(await panel.isVisible(), false);
    await writeFile(path.join(docs, 'draft.md'), '# Draft\n');
    await panel.getByRole('button', {name: 'Dismiss'}).click();
    await page.reload();
    await page.waitForResponse('**/.docsprout-preview');
    assert.equal(await panel.isVisible(), false);
    await assertClean(errors, 'Live preview');
    return 'live preview, reading position and recovery passed';
  } finally {
    await page.close();
    if (preview?.exitCode === null && preview.kill()) await once(preview, 'exit');
  }
}

async function assertClean(errors, description) {
  assert.deepEqual(errors, [], `${description} should produce a clean browser console`);
}

await mkdir(artifactsDirectory, {recursive: true});
const workspace = await mkdtemp(path.join(repository, 'build', 'reader-test-'));
const siteDirectory = path.join(workspace, 'site');
let server;
try {
  if (requestedBrowser && !Object.hasOwn(browsers, requestedBrowser)) {
    throw new Error(`Unknown browser ${requestedBrowser}; choose chromium, firefox or webkit`);
  }
  await buildSite();
  const served = await serveSite();
  server = served.server;
  const {baseUrl} = served;
  for (const [browserName, engine] of Object.entries(browsers).filter(([name]) => !requestedBrowser || name === requestedBrowser)) {
    const logFile = path.join(artifactsDirectory, `${browserName}.log`);
    try {
      const browser = await engine.launch({headless: true, timeout: 30_000});
      try {
        const browserVersion = browser.version();
        const checks = [
          await checkThemeGuide(browser, browserName, baseUrl),
          await checkLivePreview(browser, browserName),
          await checkSearch(browser, baseUrl, assertClean),
          await checkIndexStates(browser, baseUrl),
          await checkAccessibilityAndLayouts(browser, browserName, baseUrl, browserVersion),
        ];
        results.push({browser: browserName, version: browserVersion, checks});
        const message = `${browserName} ${browserVersion}: ${checks.join('; ')}`;
        console.log(message);
        await writeFile(logFile, `${message}\n`, 'utf8');
      } finally {
        await browser.close();
      }
    } catch (error) {
      const message = `${browserName}: ${error.stack || error.message}`;
      await writeFile(logFile, `${message}\n`, 'utf8');
      throw new Error(`${message}\nIf the browser is missing, run: npx playwright install ${browserName}`, {cause: error});
    }
  }
} catch (error) {
  failure = error;
  const message = error.stack || error.message;
  await writeFile(path.join(artifactsDirectory, 'run.log'), `${message}\n`, 'utf8');
  console.error(message);
  process.exitCode = 1;
} finally {
  if (server) {
    try {
      await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve()));
    } catch (error) {
      failure ??= error;
      process.exitCode = 1;
      console.error(`Server cleanup failed: ${error.stack || error.message}`);
    }
  }
  await rm(workspace, {recursive: true, force: true, maxRetries: 3});
  await writeFile(path.join(artifactsDirectory, 'results.json'), `${JSON.stringify({
    node: process.version,
    browser: requestedBrowser || 'all',
    results,
    failure: failure?.message,
  }, null, 2)}\n`, 'utf8');
}
