# How DocSprout renders Markdown

Most sections of this page show the Markdown source first, in a code block,
then the same content rendered by DocSprout underneath. Write the source in a
published file under `docs/`, save it and check the result in your
[local preview](building.md#preview-while-you-write).

For diagrams, use an exported SVG or raster image with descriptive alternative
text. [Draw one idea at a time](writing-great-docs.md#draw-one-idea-at-a-time)
shows the workflow; Mermaid and Graphviz fences display as code.

The examples use only the Markdown that DocSprout supports. Common syntax it
leaves alone is listed under
[What DocSprout does not render](#what-docsprout-does-not-render).

## Headings and the page outline

A page begins with one `#` heading. DocSprout uses it as the search result
title. The navigation label comes from the layout, so a long title like *How
DocSprout renders Markdown* can appear as *Markdown showcase* in the sidebar.
Use `##` for each section.

```markdown
# Page title

## A section

### A subsection
```

Levels three to six below are real headings. Each has a link in the page
outline. `docsprout audit` warns if you skip a level, such as going straight
from `##` to `####`. Plain words make the outline easy to scan.

### Example heading level three

#### Example heading level four

##### Example heading level five

###### Example heading level six

## Emphasis and inline code

```markdown
**strong emphasis**, *emphasis*, `inline code`, and ~~deleted words~~
```

**strong emphasis**, *emphasis*, `inline code`, and ~~deleted words~~ — write
it that way in prose. Only asterisks make emphasis; `__underscores__` stay
literal, so `snake_case` names need no escaping. Asterisks must touch the
words they wrap: `2 * 3 * 4` stays arithmetic. A code span keeps its characters exact: the typographic conversion
described below never touches it, so `--flag` and `a--b` survive untouched.

Strikethrough uses double tildes:

```markdown
Use ~~deleted words~~ sparingly.
```

Rendered:

Use ~~deleted words~~ sparingly.

Inline code is literal: Markdown-looking syntax inside backticks never becomes
an element:

```markdown
`![mark](assets/docsprout-mark.svg)` `[Build](building.md)` `**bold**` `~~deleted~~` `$x^2$`
```

Rendered:

`![mark](assets/docsprout-mark.svg)` `[Build](building.md)` `**bold**` `~~deleted~~` `$x^2$`

The code spans above display exactly what was written. No image, link,
emphasis, strikethrough, or math element is created from inside a code span.

Emphasis and code can sit inside a link label, as in **bold text inside
[this link](building.md)**.

## Links

```markdown
Start with [Build and inspect your site](building.md), jump to
[Headings and the page outline](#headings-and-the-page-outline) on this
page, or open [KaTeX](https://katex.org/).
```

Rendered:

Start with [Build and inspect your site](building.md), jump to
[Headings and the page outline](#headings-and-the-page-outline) on this
page, or open [KaTeX](https://katex.org/).

Three target types appear above: a page in this site, a heading on this
page, and an external site. Link targets are checked while the site builds.
Only `http`, `https` and `mailto` addresses are allowed; relative `.md`
targets must name a page that is published in `layout.json`; and `#fragment`
jumps must match a heading on the target page. Anything else stops the build
with a message that names the file. A target may contain balanced
parentheses, as Wikipedia addresses such as `.../Pascal_(programming_language)`
do.

## Images

```markdown
![DocSprout project mark](assets/docsprout-mark.svg)
```

![DocSprout project mark](assets/docsprout-mark.svg)

Image files live under `docs/` and are referenced from the page, so this file
uses `assets/...`. Alt text after the `!` is required: it is what a screen
reader announces and what remains when the image fails to load. Large images
shrink to the reading column, while small marks such as the one above keep
their own size.

## Lists

```markdown
- First item
- Second item
  - Nested item
  - Another nested item

1. First step
2. Second step

- [x] Task already done
- [ ] Task still open
```

Rendered:

- First item
- Second item
  - Nested item
  - Another nested item

1. First step
2. Second step

- [x] Task already done
- [ ] Task still open

Bullets accept `-`, `*` or `+`; numbered items accept `1.` or `1)`. Indent
two spaces to nest, and write `- [ ]` or `- [x]` for a task. Text wrapped onto
the next indented line joins the same item, while a blank line starts a new
list.

The first number sets the starting step; later items count upward. This lets
you continue instructions after an explanation:

```markdown
3. Build the site.
4. Inspect the result.
```

3. Build the site.
4. Inspect the result.

A code block indented under an item belongs to that step, with or without a
blank line before it:

~~~markdown
1. Check the pages in your project.

   ```bash
   docsprout check
   ```

2. Preview the site.
~~~

1. Check the pages in your project.

   ```bash
   docsprout check
   ```

2. Preview the site.

## Tables

```markdown
| Example | Meaning | Result |
| --- | --- | --- |
| `4 | 1` | Bitwise OR in Python | `5` |
| `$P(A|B)$` | Conditional probability | $P(A|B)$ |
```

Rendered:

| Example | Meaning | Result |
| --- | --- | --- |
| `4 | 1` | Bitwise OR in Python | `5` |
| `$P(A|B)$` | Conditional probability | $P(A|B)$ |

The first row is the header, the divider needs three or more dashes, and each
row needs a cell for every column. Column alignment markers such as `:---`
are accepted but ignored; alignment is set by the theme. Wide tables scroll
sideways on narrow screens. A pipe inside inline code or math belongs to the
example, so both rows above have three cells.

## Blockquotes

```markdown
> An ordinary quotation.
>
> A second paragraph in the same quotation.
```

Rendered:

> An ordinary quotation.
>
> A second paragraph in the same quotation.

An ordinary quotation becomes a `<blockquote>`. A callout below starts the
same way but adds a label in square brackets and renders as a highlighted
aside instead. Both are supported; they look different on purpose.

## Callouts

A callout is a special blockquote with a label in square brackets. For an
ordinary quotation, see [Blockquotes](#blockquotes). Only these four labels
exist:

```markdown
> [!NOTE] Supporting detail that does not interrupt the task.

> [!TIP] A faster or safer way to finish.

> [!IMPORTANT] Something the reader must not miss.

> [!WARNING] A recoverable risk to check first.
```

Rendered:

> [!NOTE] Supporting detail that does not interrupt the task.

> [!TIP] A faster or safer way to finish.

> [!IMPORTANT] Something the reader must not miss.

> [!WARNING] A recoverable risk to check first.

The marker must begin the line, and further `>` lines underneath join the
same callout. Any other label, such as `CAUTION`, stops the build.

## Definition lists

A term on its own line, then a colon and the description. This shape suits
reference pages:

```markdown
Preview server
: Serves the built site locally and rebuilds after a saved change.
Audit
: Reports objective documentation problems in the published pages.
```

Rendered:

Preview server
: Serves the built site locally and rebuilds after a saved change.
Audit
: Reports objective documentation problems in the published pages.

Terms follow one another directly and a blank line ends the list. The
[Glossary](glossary.md) is built from terms in this shape.

## Horizontal rules

Three or more `-`, `_`, or `*` characters on a line of their own become a
rule. These three forms are equivalent:

```markdown
First section.

---

Second section.
```

Rendered:

First section.

---

Second section.

`***` and `___` on their own line render the same `<hr>`. Start a new section
with a `##` heading for structure; use a rule only for a visual break inside
one section.

## Code blocks

Three backticks on their own line open a code block, a language name may
follow them, and three backticks close it. Only the language may follow the
backticks: an extra word makes the line unrecognisable as a fence, which
leaves the block open and stops the build.

Three tildes (`~~~`) work the same way, and a block closes only on the marker
that opened it. Use tildes to show a backtick fence inside a code block:

~~~markdown
## Install DocSprout

```bash
python -m pip install "docsprout"
```
~~~

Fence markers start at column 0, except under a list item, where they are
indented to the item's text.

DocSprout highlights `json`, `python`, `bash`, `yaml`, `markdown`, `pascal`
and their short aliases locally — no network, no CDN. Any other language is
shown as plain escaped text in a labelled block. A copy control appears on
every code block.

```python
def greet(name: str) -> str:
    return f"Hello, {name}"
```

```json
{"project": {"name": "Star Mapper"}, "schema_version": 1}
```

```bash
docsprout build --output build/site
```

```text
Anything that is not a highlighted language stays exactly as written.
```

## Mathematics

Inline math uses single dollar delimiters:

```markdown
Euler's identity is $e^{i\pi} + 1 = 0$.
```

Euler's identity is $e^{i\pi} + 1 = 0$.

The opening `$` must touch the formula and the closing `$` must follow it
directly, not be followed by a digit. Prices such as $5 and $10 therefore
stay prose.

Inline math is TeX, not Markdown: link and image syntax inside dollars is
never resolved or audited:

```markdown
$[x](building.md)$ stays TeX, not a link.
```

Rendered:

$[x](building.md)$ stays TeX, not a link.

Display math stands on its own line:

$$
\int_0^1 x^2\,dx = \frac{1}{3}
$$

A fenced `math` block is the clearest source for a long expression. Math is
rendered by the bundled KaTeX runtime, so it works offline; see
[Mathematics](math.md) for details.

## Typographic punctuation

```markdown
"Quoted words", an apostrophe like don't, an em dash --- like this,
an en dash -- like this, and a closing ellipsis...
```

"Quoted words", an apostrophe like don't, an em dash --- like this, an en
dash -- like this, and a closing ellipsis... The conversion happens in prose
only: code spans, math and link targets keep their exact characters, so
`--flag` never becomes a dash. [Authoring recipes](authoring-recipes.md)
explains the rule in full.

## What DocSprout does not render

This Markdown is deliberately small. The syntax below prints literally, or
does something other than what other tools do. Each example is shown inside
a code block; the line after it explains what happens.

> [!WARNING] Two mistakes stop the build rather than printing literally: an
> admonition label outside NOTE, TIP, IMPORTANT and WARNING, and a code fence
> left unclosed. The terminal message names the file and the line.

Standard blockquotes, strikethrough, and horizontal rules are supported and
documented above: see [Blockquotes](#blockquotes),
[Emphasis and inline code](#emphasis-and-inline-code), and
[Horizontal rules](#horizontal-rules).

Footnotes are not collected:

```markdown
A claim[^1].

[^1]: The source of the claim.
```

Both lines print as written. Put the note in a callout or in a definition
list.

Page front matter has no special meaning. A `---` block at the top of the
file is not treated as metadata: each `---` line becomes a horizontal rule:

```markdown
---
title: My page
---

The real content starts here.
```

Delete the front matter; site settings belong in
[Configuration](configuration.md), in `docsprout.json` and `layout.json`.

Angle-bracket autolinks are not recognised:

```markdown
Open <https://example.com> for details.
```

The angle brackets appear in the output. Write the label and the target in
the link form shown under [Links](#links).

Raw HTML is escaped and shown as text, never executed:

```markdown
<span style="color: red">Warning</span>
```

The reader sees the tags themselves. Write Markdown instead, and use
[Custom CSS](custom-css.md) for presentation.

Underscores do not make emphasis:

```markdown
__bold__ and _italic_ stay literal
```

Use double asterisks around bold text and single asterisks around italic
text.

Indented code blocks are treated as paragraphs:

```markdown
    docsprout build
```

Four spaces are not a code block here. Use three backticks instead.

Setext heading underlines do not exist:

```markdown
A section title
---------------
```

The underline becomes a horizontal rule after the title. Write `## A section
title` instead, with the hashes at the start of the line.

Trailing spaces do not force a line break:

```markdown
first line  
second line
```

The two lines are joined into one sentence. Begin a new paragraph with a
blank line.

Link titles are not supported:

```markdown
[Docs](building.md "Hover text")
```

The quoted text ends up inside the address and breaks the link. Leave it
out.

## Cheat sheet

One file containing the syntax from this page. Copy it into `docs/`, add it
to `layout.json`, point the image at a file you have or delete that line, and
run `docsprout serve` to see every construct at once:

```markdown
# My page title

## A section

### A subsection

**strong**, *emphasis*, `inline code`, ~~deleted~~

`![image](image.svg)` stays literal in code

[Site link](https://example.com)

![Descriptive alt text](assets/image.svg)

- Bullet
  - Nested bullet

1. Numbered step

- [ ] Open task
- [x] Done task

> An ordinary quotation.

> [!NOTE] A callout.

---

| Column | Column |
| --- | --- |
| Cell | Cell |

Term
: Description

Euler's identity is $e^{i\pi} + 1 = 0$.

"Smart" punctuation converts --- in prose only.
```

## Where to go next

- [Write documentation people can use](writing-great-docs.md) for structure
  and voice before you write more pages.
- [Your first DocSprout site](beginners-guide.md) builds a site from an
  ordinary project folder.
- [Authoring recipes](authoring-recipes.md) for page layouts that suit a
  library, an application or an API reference.
- [Mathematics](math.md) for the bundled KaTeX setup.
- [Visual fixtures](visual-fixtures.md) for every component in every theme
  and colour mode.
- [Glossary](glossary.md) for any term used on this site.
