# Your first DocSprout site

Open a terminal in your project folder. You need Python 3.10–3.14 and
internet access for installation.

## Start the preview

```bash
python -m pip install "https://github.com/ikelaiah/docsprout/archive/refs/tags/v1.22.0.zip"
docsprout init
docsprout serve
```

Open [your site](http://127.0.0.1:8000/). Keep the terminal open.
If the page won’t load, [check the preview address and port](troubleshooting.md#local-preview).

`init` uses your README and existing Markdown under `docs/`. If you have
neither, it creates `docs/index.md`. Open the home page in your editor,
change a sentence and save. The browser refreshes and keeps your place.

## Add a page

Create `docs/quick-start.md` with this text.

```markdown
# Quick start

Run the sample project.
```

In the local preview, choose **Copy entry**. Paste it into the relevant
`pages` list in `docs/layout.json`. Separate entries with a comma and save.
Choose **Dismiss** to leave a draft unpublished.

The repository-root `README.md` uses `"source": "root"`. Keep its entry
when adding the new page.

```json
{
  "schema_version": 1,
  "home": {"path": "README.md", "source": "root"},
  "unlisted": "exclude",
  "navigation": [
    {
      "title": "Overview",
      "pages": [
        {"title": "Overview", "path": "README.md", "source": "root"},
        {"title": "Quick start", "path": "quick-start.md"}
      ]
    }
  ]
}
```

With `"unlisted": "exclude"`, only listed pages appear on the site.
Keep `"path": "index.md"` as the home for a project that starts with `docs/index.md`.

## Make it yours

Choose **Quick start** in the preview and check the new page. If it
is missing, compare the filename with the path in the layout.

Change `project.name` in `docs/docsprout.json` to set the name above
the menu. [Compare themes](themes.md) to choose a style.

## Check and share

Press Ctrl+C to stop the preview. Run these commands from the same folder.

```bash
docsprout check
docsprout build
```

Open `build/docs-site/index.html`. You can [share the folder as a ZIP](building.md#ship-a-zip)
or [publish to GitHub Pages](github-pages.md).
