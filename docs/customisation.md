# Customising sections and identity

This is step 2 of the
[customisation order](configuration.md#changing-colours-logo-and-presentation):
use configuration to rename sections, choose colours, add project links and use
a small project mark in the header.
DocSprout keeps the page layout and accessibility behaviour working, so you do
not need to copy or maintain its CSS.

## Before and after: navigation

Edit the `navigation` value inside your existing `docs/layout.json`; leave its
`schema_version`, `home` and `unlisted` entries unchanged. Before, a small site
has one section:

```json
{"navigation": [{"title": "Getting started", "pages": [{"title": "Overview", "path": "index.md"}]}]}
```

After, replace that `navigation` value with deliberate sections in the same
written order. Entries inside a section's `pages` list use either `"path"`
for a directly listed page or `"pages"` for a collapsible subgroup:

```json
{"navigation": [
  {"title": "Getting started", "pages": [
    {"title": "Overview", "path": "index.md"},
    {"title": "Quickstart", "pages": [{"title": "Your first site", "path": "beginners-guide.md"}]}
  ]},
  {"title": "Reference", "pages": [{"title": "API", "path": "reference/api.md"}]}
]}
```

## Before and after: project identity

### Before (default configuration)

With no `theme` or `identity` object, this configuration uses DocSprout's default
blue colour preset and its built-in document mark:

```json
{
  "schema_version": 1,
  "project": {"name": "Example-FP"}
}
```

The top header shows the built-in document mark immediately before
`Example-FP`. Its accent and highlight colour use the default blue pair. There
is no custom identity footer or link, so generated pages have no identity
footer at their bottom.

### After (DocSprout's own configuration)

DocSprout's documentation site uses this curated non-default preset and local
identity asset:

```json
{
  "schema_version": 1,
  "project": {"name": "DocSprout"},
  "theme": {"preset": "purple"},
  "identity": {
    "logo": "docs/assets/docsprout-mark.svg",
    "footer": "Built with DocSprout.",
    "links": [{"label": "Project", "url": "https://github.com/ikelaiah/docsprout"}]
  }
}
```

Fields that are not relevant here, such as `banner` and `homepage`, are
omitted for brevity. You can inspect the complete maintained
[`docs/docsprout.json`](https://github.com/ikelaiah/docsprout/blob/v1.21.1/docs/docsprout.json)
and its [local SVG asset](https://github.com/ikelaiah/docsprout/blob/v1.21.1/docs/assets/docsprout-mark.svg).
On generated DocSprout pages, purple is the accent and highlight colour; the
potted sprout mark (green leaves, brown soil and a beige pot) appears immediately
before the project name in the top header;
`Built with DocSprout.` appears at the bottom in the footer; and the `Project`
link appears in that same footer.

## Add a header logo

`identity.logo` is an optional repository-local path to an SVG or PNG. The
DocSprout configuration above is the maintained logo example: it copies
`docs/assets/docsprout-mark.svg` into the built site and shows it immediately
before `DocSprout` in the top header. Use its configuration and asset together as
the starting point for your own mark.

Create your image at the configured path before building. Paths must stay
inside the repository; absolute paths, parent-directory traversal and other
image formats are rejected. The logo is constrained to a small square header
area and uses `object-fit: contain`, so unusually wide or tall marks keep their
aspect ratio without pushing the title or controls out of place.

The project name remains the accessible name of the header link. The image is
decorative because the adjacent text already names the project. Omit
`identity.logo` to retain DocSprout's built-in document mark.
