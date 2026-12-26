# Build and inspect your site

`docsprout serve` is the fastest way to read your site while writing. Use
`docsprout build` when you want the static files: a folder you can archive,
upload to any static host, or inspect without the preview server.

## Find a section

Press `/` outside a text field and type `reading width`. The first result
shows **Reading width**, the page it belongs to and a short excerpt.
Use the arrow keys and Enter to jump to that heading. Escape closes the
list and keeps your query. Search stays within the selected release.

## Preview while you write

When you save a new, unlisted page on the default local server, choose
**Copy entry** and paste it into your JSON or Markdown layout. Suggestions
appear only for layouts that allow unpublished pages. Existing drafts stay quiet.

Run `docsprout serve` and open the [local preview](http://127.0.0.1:8000/).
Leave the terminal running while you edit. DocSprout watches `README.md`,
`docs/`, and the configured logo, banner and custom stylesheet even when
those assets live elsewhere in the repository.

Save a sentence and watch it change in the browser. The preview uses
the nearest heading to keep your place when you
edit earlier sections. If that heading disappears, it uses the previous
scroll position.

Try linking to a missing page with `[Setup](missing.md)`. The last good page
stays on screen. A notice names the source file and the broken link. You can
dismiss it while you work. Fix the link and save again to see the corrected
page. The notice clears automatically.

With JavaScript disabled, check the terminal for errors and reload
the browser after a successful rebuild. Press `Ctrl+C` to stop the server.
Only pages served by `docsprout serve` include the live preview script.

## Build once

```bash
docsprout build
```

The build validates the configuration first, then writes the complete site to
`build/docs-site` and prints the page count. The output is offline-ready: every
asset is local, and `index.html` opens directly in a browser.

## Read and print offline

Extract the whole ZIP into one folder. Open `index.html` in your browser
and try a search. The local copy uses `assets/search-data.js`, so you can
search without a server or internet access. Keep the assets folder beside
the pages. If your browser blocks local scripts, [serve the folder
locally](troubleshooting.md#search-says-search-is-unavailable).

Press Ctrl+P (Command+P on a Mac) to print the current page or save it as
a PDF. Check the preview at your chosen paper size. The print layout wraps
long commands and table cells and keeps headings with the text that follows.

## Print a complete manual

Run `docsprout build --manual`. Open `build/docs-site/manual.html` to read
all chapters in menu order. Select a chapter in the contents or use your
browser's Print command to save the whole book as a PDF.

You can send the HTML file on its own. It embeds common local images, math
fonts and styles. Remote images still need a connection. For downloads and
other linked assets, share the full folder or combine `--manual` with
`--offline-archive`. The path `manual.html` must be free.

## Rebuild safely

Single-site builds prepare their files beside the output folder and replace it
only after rendering succeeds. If a link, configuration or rendering error
stops a rebuild, the previous site stays available. A first build that fails
does not leave a partial site. This also keeps a working `serve` preview
readable while you fix the source.

| Option | Effect |
| --- | --- |
| `--output <folder>` | Write somewhere else, such as `dist/site`. DocSprout marks generated folders with `.docsprout-site` and refuses to replace a folder it does not own. |
| `--release <name>` | Set the release label shown on the home page. Without `docs/versions.json`, the default label is `preview`; with a manifest, the default is its `current` release. |
| `--root <folder>` | Build a project in another folder instead of the current one. Every command accepts `--root`; the maintained [visual fixture](https://github.com/ikelaiah/docsprout/blob/main/docs/visual-fixtures.md) uses it in its build recipe. |
| `--offline-archive <file.zip>` | Also write a deterministic ZIP of the site plus a `.sha256` sidecar file. |

## Ship a ZIP

```bash
docsprout build --release 1.21.1 --offline-archive dist/docsprout-docs-1.21.1.zip
```

The release label used for an offline archive must start with a letter or
number and otherwise contain only letters, numbers, dots, underscores or
hyphens. The archive stores the built pages under `docsprout-docs-<release>/`
with fixed metadata, so building the same content twice produces byte-identical files. The
ownership marker is not included. The sidecar `...zip.sha256` records the
digest for verification.

## Build every release

When `docs/versions.json` exists, `docsprout build-all` builds the current
documentation and every declared historical release into one site, each under
its own path. The [historical documentation guide](historical-docs.md) covers
the release order, and `docsprout check-release` validates the manifest first.

`build-all` stages the complete versioned site and replaces its output only
after every release succeeds. If any historical release fails to build, the
previous complete site remains available.

## Start with `doctor`

`docsprout doctor` inspects the project without changing files. Its output is a
plain list:

- `Project root:` the folder being inspected;
- `Documentation:` modern configuration with a page count, or legacy discovery;
- `WARNING:` advisory lines, such as a legacy `docs/dockit.json` filename;
- `Versions:` either a manifest summary with `Status: versioned release
  configured`, or `no versions.json (single-release preview only)`,
  `Status: preview-ready`;
- `Release refs:` verification that each tag or SHA resolves; the current
  release must also match `HEAD`;
- `GitHub Pages workflow:` or `Pages:` the managed workflow state, an update
  hint, or a note that no DocSprout workflow was detected;
- `ERROR:` blocking problems. The command exits `1` when any appears.

Use it before `serve`, `build` or `github-pages` to confirm the shape of the
project. The [troubleshooting guide](troubleshooting.md) maps its messages to
fixes.

## Fix the most likely failures

- The output folder exists and is not owned by DocSprout:
  [Build and output](troubleshooting.md#build-and-output).
- A link or heading anchor fails validation:
  [Audit your documentation](audit.md).
