# Markdown and mathematics

Use one `#` heading for the page title. Each `##` heading creates a
section that readers can find in the outline and search results.

## Quick reference

Try `**bold**`, `~~deleted~~`, `$x^2$` and `[Build](building.md)`.

## Horizontal rules

Put `---`, `***` or `___` on a separate line to divide sections.

## Sample page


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


## Images and diagrams

`![mark](assets/docsprout-mark.svg)` shows a file relative to your page.
Save the image first. Describe what the image shows in the brackets.

Place a diagram on its own line with blank lines around it. Select it to
enlarge it. Use **+** and **−** to zoom, arrow keys to pan, **0** to fit
and Escape to return. Try the [build diagram](architecture.md#follow-one-build).

## Draw a flowchart

Use `->` for the next stage and `|` for parallel steps. The same text
produces an accessible SVG in the site's colours. Select it to zoom.

~~~markdown
```diagram
Markdown -> Check links | Render pages -> Publish
```
~~~

```diagram
Markdown -> Check links | Render pages -> Publish
```

Use 2–16 stages, up to four labels per stage and 64 characters per label.
Put a single step between parallel stages. For arbitrary connections or
cycles, embed your own SVG as an image.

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

## Code blocks

Add a language after the opening backticks. Use braces for optional
line numbers, a filename without spaces and highlighted lines.

~~~markdown
```pascal {file=hello.pas numbers highlight=2-3}
program Hello;
begin
  WriteLn('Hello');
end.
```
~~~

```pascal {file=hello.pas numbers highlight=2-3}
program Hello;
begin
  WriteLn('Hello');
end.
```

Count from 1. Combine ranges with commas, for example `highlight=1,3-4`.
**Copy code** copies the source without the filename or line numbers.
Use three tildes to show backticks inside a block.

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
[Mathematics](https://github.com/ikelaiah/docsprout/blob/main/docs/math.md) for details.
