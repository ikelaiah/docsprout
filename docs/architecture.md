# Architecture

DocSprout is a command-line application that turns project-owned Markdown and
navigation into static files. A consuming project owns its content and visual
identity; the installed package supplies the renderer, CSS and browser code.

## Follow one build

![A listed quick-start.md becomes quick-start.html. The build checks its links before replacing the output folder.](assets/build-pipeline.svg)

[Open the build diagram at full size](assets/build-pipeline.svg).

Suppose `docs/index.md` is your home page and your layout also lists
`docs/quick-start.md`. Run `docsprout build`. The guide becomes
`build/docs-site/quick-start.html` and its text becomes searchable through
`search-index.json`. If a link in the guide is broken, the build reports the
error and leaves the previous output in place.

## What gets published

The layout lists published pages. Paths under `docs/` stay relative to that
folder. If `quick-start.md` links to an image, the builder copies that
image too. Leave drafts out of the layout and set `unlisted` to `exclude`.

## Where the files go

Open `build/docs-site/index.html` after a [build](building.md). Upload
the complete folder so styles, images and search work. Use
[versioned builds](historical-docs.md) for separate copies of older guides.
