# Choose colours and a visual theme

Compare Classic, Paper, E-ink and Glassmorphic on the same map-reading
guide. Choose **Light** or **Dark** under **Mode** to switch all four
previews. On a phone, open **Display** first. Select any preview to see
it at full size.

- **Classic** `classic`
  *Classic 2.0 highlights the current page and matches code panels to your colour mode.*
  [![Classic in light mode with a pale code panel and a tip](assets/theme-previews/classic-light.png)](assets/theme-previews/classic-light.png)
  [![Classic in dark mode with a charcoal code panel and coloured syntax](assets/theme-previews/classic-dark.png)](assets/theme-previews/classic-dark.png)
- **Paper** `paper`
  *Serif type and warm colours give long guides the feel of a printed book.*
  [![Paper in light mode with serif text and a cream code panel](assets/theme-previews/paper-light.png)](assets/theme-previews/paper-light.png)
  [![Paper in dark mode with warm ivory type on a brown page](assets/theme-previews/paper-dark.png)](assets/theme-previews/paper-dark.png)
- **E-ink** `e-ink`
  *Ruled tables and bold keywords keep reference pages clear in monochrome.*
  [![E-ink in light mode with black rules, a dashed tip and a grid table](assets/theme-previews/e-ink-light.png)](assets/theme-previews/e-ink-light.png)
  [![E-ink in dark mode with pale rules and bold keywords on charcoal](assets/theme-previews/e-ink-dark.png)](assets/theme-previews/e-ink-dark.png)
- **Glassmorphic** `glassmorphic`
  *Rounded panels and soft tints carry your brand colour into product guides.*
  [![Glassmorphic in light mode with a cool tint and rounded code panel](assets/theme-previews/glassmorphic-light.png)](assets/theme-previews/glassmorphic-light.png)
  [![Glassmorphic in dark mode with a deep blue background and soft highlights](assets/theme-previews/glassmorphic-dark.png)](assets/theme-previews/glassmorphic-dark.png)

On narrow screens, Tab to a wide table or code sample and use the arrow
keys to scroll across it. The copy button stays in view.

## Set your style

Use the **Style** menu to try a style on this whole page. To use it in your
own project, open `docs/docsprout.json` and set `theme.style` to the lowercase
name beside the preview. All four previews use the `teal` preset.

Here’s a complete example for Paper. If your file already has a `theme`
section, edit just the settings you want to change.

```json
{
  "schema_version": 1,
  "project": {"name": "MyLibrary-FP"},
  "theme": {
    "preset": "teal",
    "style": "paper"
  }
}
```

Save the file and [preview your site](building.md#preview-while-you-write).
The [single-version example](https://github.com/ikelaiah/docsprout/tree/v1.22.0/examples/single-version)
also uses Paper. To add a logo or banner, follow the
[customisation guide](configuration.md#changing-colours-logo-and-presentation).

## Two choices that do different jobs

**Style** sets the typography, code blocks, tables and other page details.
Classic is the default. Rebuild with v1.22.0 to use Classic 2.0. Your
`classic` setting and brand colours carry over. The homepage hero now has
an even outline on all sides. If you customise syntax colours in CSS,
check them against both the light and dark code panels.

To let readers switch styles, add
`"style_picker": true` inside `theme`. Your chosen style is their starting
point.

**Mode** controls light and dark colours. Every site offers **System**,
**Light** and **Dark**. System follows the reader’s device. DocSprout
remembers the reader’s choices when browser storage is available.

All four styles use system fonts and local assets. Links in the article
stay underlined, so readers can recognise them by more than colour.

## E-ink and Glassmorphic in practice

**E-ink** shows code on a pale background in light mode and a near-black
background in dark mode. It uses a single ink colour for links, controls, focus rings and
syntax, even if you set an accent. It distinguishes callouts by their
borders. Tips have a dashed line, important notes have a double line and
warnings have a frame.

**Glassmorphic** uses your accent to tint the background and highlight
the home page. Browsers that lack blur support use solid panels. The
[contrast checks](#one-accent-is-enough) account for the background tints.

## Pick an accent colour

The supported presets are:

| Preset | Good starting point for |
| --- | --- |
| `blue` | A familiar general-purpose site |
| `teal` | Libraries and developer tools |
| `ocean` | A calm technical site |
| `purple` | A more distinctive project identity |

Each preset provides link and highlight colours for both light and dark modes.

If your project already has accessible brand colours, you can provide exact
hexadecimal values:

```json
{
  "schema_version": 1,
  "project": {"name": "MyLibrary-FP"},
  "theme": {
    "accent": "#0f766e",
    "accent_secondary": "#0891b2",
    "style": "classic"
  }
}
```

Test custom colours in both Light and Dark mode. Links, selected navigation and
keyboard focus must remain easy to see. A preset is safer when you are unsure.
The maintained
[minimal example](https://github.com/ikelaiah/docsprout/tree/v1.22.0/examples/minimal)
uses the exact teal values shown above; its built links, selected navigation
and focus state use that accent.

## One accent is enough

You do not have to choose two colours. When you set `theme.accent` without
`accent_secondary`, DocSprout derives an analogous secondary from it, so a
single brand colour still produces a complete theme. An explicit `accent`
overrides the preset's accent, and the derived secondary then comes from that
accent, not from the preset pair. Curated presets keep their documented colour
pair when you do not set an accent.

DocSprout also proves the brand colour against every reading surface it ships.
Link (`--dk-interactive`) and focus (`--dk-focus-ring`) values are computed for
each accented visual style and colour mode (E-ink uses ink instead): the exact accent is kept wherever it meets
WCAG AA contrast, and a verification-safe variant is substituted where it
cannot. If your accent fails AA on the light page background,
`docsprout check` prints a note and `docsprout audit` reports `DK104` with the
corrected colour. Decorative surfaces keep using the exact accent you
configured, and filled actions use an internal `--dk-on-interactive` foreground
chosen for contrast.

## Add a banner only when it helps

A home-page banner can show a project logo or useful illustration. It renders
as a full-width band at the top of the home-page hero, above the heading. Save
the image inside your repository first, then reference it and describe it for
people who cannot see it. The file must already exist: `docsprout build` stops
with a validation error when it is missing or unsafe.

```json
{
  "schema_version": 1,
  "project": {"name": "MyLibrary-FP"},
  "banner": {
    "path": "docs/assets/project-banner.svg",
    "alt": "MyLibrary-FP logo"
  }
}
```

The `alt` text should communicate the image's meaning. Use empty `alt` text only
when the image is purely decorative and adds no information.

The maintained [visual fixture](https://github.com/ikelaiah/docsprout/blob/main/docs/visual-fixtures.md) configures the local
`docs/assets/visual-fixture-banner.svg` asset. Build that fixture to see its
banner above the opening content; it is the reproducible banner example, not a
configuration you need to edit by hand.

## The documented `--dk-*` tokens

Since v0.18, the public customisation token family is namespaced `--dk-*`;
v1.0.0 is the stable commitment to the documented family. v1.1.0 renews
that commitment under the DocSprout name without changing a single token.
These tokens are ordinary CSS custom properties defined on the document root
in every visual theme and colour mode. They are usable from the [custom CSS
escape hatch](custom-css.md) and by any tooling that reads generated styles:

| Token | Meaning |
| --- | --- |
| `--dk-accent` | primary accent (links, selection, active navigation) |
| `--dk-accent-secondary` | secondary accent (hover underlines, highlights) |
| `--dk-bg` | page background |
| `--dk-surface` | elevated surfaces (controls, code chips, callouts) |
| `--dk-text` | primary text |
| `--dk-muted` | secondary text and quiet labels |
| `--dk-border` | separators and control borders |
| `--dk-code-bg` | code block background |
| `--dk-code-text` | code text colour |
| `--dk-raised` | popup/raised surfaces (search results) |
| `--dk-focus-ring` | visible keyboard focus colour |
| `--dk-interactive` | interactive foreground colour derived from the accent |
| `--dk-content-width` | prose column width |
| `--dk-reading-width` | comfortable reading measure inside the prose column |
| `--dk-shell-width` | full page layout width |

These fifteen tokens are the documented customisation contract for 1.x.
Classic, Paper, E-ink and Glassmorphic each define them in Light, Dark and System modes;
the contract is regression-tested. **Internal** variables that DocSprout uses but
does not document—radii, fonts, spacing scales, shadow, control heights and
anything else whose name begins with `--dk-`—are not part of the contract and
may change between releases. Pre-1.0 note: v0.18 renamed the earlier generic
tokens (`--bg`, `--text`, `--interactive`, …) to this family; see the
[Migration guide](migration.md) if you referenced the old names.

## Custom CSS: the advanced escape hatch

Custom CSS is optional, advanced and repository-local. It loads after
DocSprout's styles so it can deliberately override them, and DocSprout guarantees
the safe inclusion mechanics—but the accessibility of the CSS you write is
your responsibility. Ordinary sites need [presets and exact
colours](themes.md#pick-an-accent-colour) only. See
[Custom CSS (advanced)](custom-css.md) for the complete contract and the
maintained example.

Run `docsprout check` after every configuration change. The maintained
[visual fixtures](https://github.com/ikelaiah/docsprout/blob/main/docs/visual-fixtures.md) explain how to review phone, tablet,
desktop, keyboard and colour-mode behaviour.
