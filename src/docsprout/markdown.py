"""A deliberately small, safe Markdown renderer for documentation prose."""

from __future__ import annotations

from dataclasses import dataclass
import html
import re
from collections.abc import Callable

from .diagrams import render_diagram
from .errors import DocSproutError
from .highlight import highlight_code, supports_language

LinkResolver = Callable[[str], str]
# A closing hash run needs a space before it, so "C#" and "F#" keep their "#".
HEADING = re.compile(r"^(#{1,6})\s+(.+?)(?:\s+#+)?\s*$")
# Backtick or tilde fences; a block closes only on its own marker.
FENCE = re.compile(r"^(```|~~~)\s*([\w+-]*)(?:\s+\{([^{}]+)\})?\s*$")
LIST = re.compile(r"^\s*[-*+]\s+(.+)$")
ORDERED = re.compile(r"^\s*\d+[.)]\s+(.+)$")
LIST_ITEM = re.compile(r"^(?P<indent>\s*)(?:(?P<unordered>[-*+])|(?P<ordered>\d+[.)]))\s+(?P<text>.+)$")
TASK = re.compile(r"^\[([ xX])\]\s+(.+)$")
# Link targets may contain one level of balanced parentheses, as in
# Wikipedia URLs such as .../Pascal_(programming_language).
_TARGET = r"(?:[^()]|\([^()]*\))"
LINK = re.compile(r"\[([^]]+)]\((" + _TARGET + r"+)\)")
IMAGE = re.compile(r"!\[([^]]*)\]\((" + _TARGET + r"+)\)")
CODE = re.compile(r"`([^`]+)`")
STRIKE = re.compile(r"~~(.+?)~~")
# Emphasis delimiters must touch their text, so "2 * 3 * 4" stays literal.
STRONG = re.compile(r"\*\*(?=\S)(.+?)(?<!\s)\*\*")
EMPHASIS = re.compile(r"(?<!\*)\*(?=[^\s*])([^*]*?)(?<!\s)\*")
HR = re.compile(r"^\s{0,3}(?:-[ \t]*){3,}$|^\s{0,3}(?:_[ \t]*){3,}$|^\s{0,3}(?:\*[ \t]*){3,}$")
TABLE_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{3,}")
# Inline math follows Pandoc: the opening $ is followed by non-space, the
# closing $ follows non-space and is not followed by a digit. "$5 and $10"
# therefore stays prose.
_MATH_OPEN = r"(?<!\\)\$(?=[^\s$])"
_MATH_CLOSE = r"(?<!\s)\$(?!\d)"
INLINE_MATH = re.compile(_MATH_OPEN + r"([^$\n]*?)" + _MATH_CLOSE)
DEFINITION_DESCRIPTION = re.compile(r"^:\s+(.+)$")
PROTECTED_INLINE = re.compile(r"(`[^`]+`|" + _MATH_OPEN + r"[^$\n]*?" + _MATH_CLOSE + r"|!?\[[^\]]*\]\(" + _TARGET + r"*\))")
LINK_COMPONENTS = re.compile(r"(!?)\[([^\]]*)\]\((" + _TARGET + r"*)\)", re.DOTALL)
PROTECTED_SPAN = re.compile(r"`([^`]+)`|" + _MATH_OPEN + r"([^$]*?)" + _MATH_CLOSE)


def mask_protected_spans(line: str) -> str:
    """Mask inline code and math spans so link/image scans ignore them.

    Shared definition of protected inline contexts reused by the auditor.
    Spans are replaced with equal-length spaces to preserve positions.
    """

    return PROTECTED_SPAN.sub(lambda match: re.sub(r"[^\n]", " ", match.group(0)), line)


def _table_cells(line: str) -> list[str]:
    """Split at visible pipes, keeping the original code and TeX in each cell."""
    row = line.strip().removeprefix("|").removesuffix("|")
    cells: list[str] = []
    start = 0
    for separator in re.finditer(r"\|", mask_protected_spans(row)):
        cells.append(row[start:separator.start()].strip())
        start = separator.end()
    cells.append(row[start:].strip())
    return cells


@dataclass(frozen=True)
class RenderedMarkdown:
    html: str
    title: str
    headings: tuple[tuple[int, str, str], ...]
    text: str
    # Zero-based source lines consumed by fenced code blocks, markers included.
    code_lines: frozenset[int] = frozenset()
    sections: tuple[dict[str, str], ...] = ()


def slugify(text: str) -> str:
    value = re.sub(r"[^\w\s-]", "", text.lower(), flags=re.UNICODE)
    return re.sub(r"[-\s]+", "-", value).strip("-") or "section"


def heading_anchor(text: str) -> str:
    """Return the stable v1 anchor for plain heading text.

    Anchors drop underscores and tildes, as they always have, so existing
    fragment links keep working while titles show the text as written.
    """
    return slugify(re.sub(r"[_~]", "", text))


def _plain(value: str) -> str:
    # Underscore emphasis is not Markdown here, so underscores are content.
    return re.sub(r"\s+", " ", re.sub(r"\*+|`+|~~", "", value)).strip()


def _fence(line: str) -> tuple[str, str, str] | None:
    """Return (marker, language, options) when *line* opens or closes a fence."""
    match = FENCE.match(line)
    return (match.group(1), match.group(2).lower() or "text", match.group(3) or "") if match else None


def _line_options(options: str, count: int, location: str) -> tuple[str, set[int]]:
    attrs = []
    marked: set[int] = set()
    seen = set()
    for item in options.split():
        key, _, value = item.partition("=")
        if key in seen:
            raise DocSproutError(f"{location}: duplicate code option {key}")
        seen.add(key)
        if item == "numbers":
            attrs.append("data-numbers")
        elif key == "file" and value:
            attrs.append(f'data-file="{html.escape(value, quote=True)}"')
        elif key == "highlight" and re.fullmatch(r"\d{1,7}(-\d{1,7})?(,\d{1,7}(-\d{1,7})?)*", value):
            for group in value.split(","):
                first, _, last = group.partition("-")
                if not 1 <= int(first) <= int(last or first) <= count:
                    raise DocSproutError(f"{location}: highlight must use lines 1 to {count}")
                marked.update(range(int(first), int(last or first) + 1))
        else:
            raise DocSproutError(f"{location}: use numbers, file=name or highlight=1,3-5")
    return "".join(" " + attr for attr in attrs), marked


def _code_block(code: list[str], language: str, options: str, location: str) -> str:
    tex = "\n".join(code)
    if language == "diagram":
        return render_diagram(tex, location)
    if language == "math":
        return f'<div class="math-display" data-tex="{html.escape(tex, quote=True)}"></div>'
    classes = f"language-{html.escape(language, quote=True)}"
    if supports_language(language):
        classes += " syntax-highlight"
    attrs, marked = _line_options(options, len(code), location)
    content = highlight_code(tex, language)
    if options:
        # Newlines remain real text. Gutter labels and filenames stay outside the copied source.
        content = "\n".join(
            f'<span class="code-line{" marked" if n in marked else ""}" data-line="{n}">{line}</span>'
            for n, line in enumerate(content.split("\n"), 1)
        )
    return f'<pre class="{classes}"{attrs}><code>{content}</code></pre>'



def _smart(value: str) -> str:
    value = value.replace("...", "…").replace("---", "—").replace("--", "–")
    output: list[str] = []
    for index, character in enumerate(value):
        previous = value[index - 1] if index else ""
        following = value[index + 1] if index + 1 < len(value) else ""
        if character == "'" and previous.isalnum() and following.isalnum():
            output.append("’")
        elif character in {'"', "'"}:
            opening = not previous or previous.isspace() or previous in "([{—–"
            if opening and following and not following.isspace():
                output.append("“" if character == '"' else "‘")
            else:
                output.append("”" if character == '"' else "’")
        else:
            output.append(character)
    return "".join(output)


def _typographic(value: str) -> str:
    parts = PROTECTED_INLINE.split(value)
    for index in range(0, len(parts), 2):
        parts[index] = _smart(parts[index])
    for index in range(1, len(parts), 2):
        link = LINK_COMPONENTS.fullmatch(parts[index])
        if link:
            parts[index] = f"{link.group(1)}[{_smart(link.group(2))}]({link.group(3)})"
    return "".join(parts)


def _emphasis(escaped: str) -> str:
    """Format escaped prose only; never pass generated HTML into this function."""
    escaped = STRIKE.sub(r"<del>\1</del>", escaped)
    escaped = STRONG.sub(r"<strong>\1</strong>", escaped)
    return EMPHASIS.sub(r"<em>\1</em>", escaped)


def _inline(value: str, resolve: LinkResolver) -> str:
    # Keep every generated element outside subsequent Markdown transforms.
    # A span has three meanings: HTML in prose, plain text in image alt, and
    # exact source (including delimiters) in a URL. Restore the right context
    # before escaping attributes; inserting rendered spans there permits XSS.
    base = "DOCSPROUT"
    while base in value:
        base += "X"
    token = re.compile(r"\x00" + re.escape(base) + r"\d+\x00")
    fragments: dict[str, str] = {}
    sources: dict[str, str] = {}
    span_text: dict[str, str] = {}

    def protect(rendered: str, source: str) -> str:
        key = f"\x00{base}{len(fragments)}\x00"
        fragments[key] = rendered
        sources[key] = source
        return key

    def restore_html(text: str) -> str:
        return token.sub(lambda match: fragments[match.group()], text)

    def restore_source(text: str) -> str:
        return token.sub(lambda match: sources[match.group()], html.unescape(text))

    def protect_span(match: re.Match[str]) -> str:
        if match.group(1) is not None:
            raw = match.group(1)
            rendered = f"<code>{html.escape(raw, quote=False)}</code>"
        else:
            raw = match.group(2)
            rendered = f'<span class="math-inline" data-tex="{html.escape(raw, quote=True)}"></span>'
        key = protect(rendered, match.group())
        span_text[key] = raw
        return key

    def target_attribute(text: str) -> str:
        return html.escape(resolve(restore_source(text)), quote=True)

    def image_element(match: re.Match[str]) -> str:
        description = html.unescape(match.group(1))
        description = token.sub(lambda span: span_text[span.group()], description)
        return protect(
            f'<img src="{target_attribute(match.group(2))}" alt="{html.escape(description, quote=True)}">',
            restore_source(match.group()),
        )

    def link_element(match: re.Match[str]) -> str:
        label = restore_html(_emphasis(match.group(1)))
        return protect(f'<a href="{target_attribute(match.group(2))}">{label}</a>', restore_source(match.group()))

    working = PROTECTED_SPAN.sub(protect_span, value)
    escaped = html.escape(_typographic(working), quote=False)
    escaped = IMAGE.sub(image_element, escaped)
    escaped = LINK.sub(link_element, escaped)
    return restore_html(_emphasis(escaped))


def render_markdown(source: str, resolve_link: LinkResolver, *, source_name: str = "Markdown") -> RenderedMarkdown:
    lines = source.splitlines()
    output: list[str] = []
    plain: list[str] = []
    starts: list[int] = []
    headings: list[tuple[int, str, str]] = []
    paragraph: list[str] = []
    seen: set[str] = set()
    code_lines: set[int] = set()
    index = 0

    def fenced_block(start: int, indent: int = 0) -> tuple[str, int]:
        """Render the fence opening at *start*; return its HTML and the next line."""
        marker, language, options = _fence(lines[start][indent:])
        current = start + 1
        code: list[str] = []
        while current < len(lines):
            closing = _fence(lines[current].strip() if indent else lines[current])
            if closing and closing[0] == marker:
                break
            line = lines[current]
            # Drop the item's indentation, never more than the line has.
            code.append(line[min(indent, len(line) - len(line.lstrip(" "))):])
            current += 1
        if current == len(lines):
            raise DocSproutError(f"{source_name}:{start + 1}: unclosed fenced code block")
        code_lines.update(range(start, current + 1))
        plain.extend(code)
        return _code_block(code, language, options, f"{source_name}:{start + 1}"), current + 1

    def item_blocks(start: int, base_indent: int) -> tuple[str, int]:
        """Render fenced code indented under a list item, across blank lines."""
        blocks: list[str] = []
        current = start
        while True:
            probe = current
            while probe < len(lines) and not lines[probe].strip():
                probe += 1
            if probe == len(lines):
                break
            candidate = lines[probe]
            indent = len(candidate) - len(candidate.lstrip(" "))
            if indent <= base_indent or not _fence(candidate.strip()):
                break
            block, current = fenced_block(probe, indent)
            blocks.append(block)
        return "".join(blocks), current

    def flush_paragraph() -> None:
        if paragraph:
            text = " ".join(part.strip() for part in paragraph)
            output.append(f"<p>{_inline(text, resolve_link)}</p>")
            plain.append(_plain(text))
            paragraph.clear()

    def render_list(start: int, base_indent: int | None = None) -> tuple[str, int]:
        first = LIST_ITEM.match(lines[start])
        if not first:
            return "", start
        base_indent = base_indent if base_indent is not None else len(first.group("indent").expandtabs(4))
        ordered = first.group("ordered") is not None
        tag = "ol" if ordered else "ul"
        start_number = first.group("ordered")[:-1] if ordered else "1"
        start_attribute = f' start="{start_number}"' if start_number != "1" else ""
        items: list[str] = []
        current = start
        while current < len(lines):
            match = LIST_ITEM.match(lines[current])
            if not match:
                break
            indent = len(match.group("indent").expandtabs(4))
            if indent < base_indent:
                break
            if indent > base_indent:
                if not items:
                    break
                nested, current = render_list(current, indent)
                # Append before the parent's closing tag, after any earlier sublist.
                items[-1] = items[-1].removesuffix("</li>") + nested + "</li>"
                continue
            if (match.group("ordered") is not None) != ordered:
                break

            item = match.group("text").strip()
            current += 1
            parts = [item]
            while current < len(lines):
                continuation = lines[current]
                continuation_match = LIST_ITEM.match(continuation)
                if not continuation.strip() or not continuation[0].isspace():
                    break
                if continuation_match or _fence(continuation.strip()):
                    break
                parts.append(continuation.strip())
                current += 1
            item = " ".join(parts)
            task = TASK.match(item) if not ordered else None
            if task:
                complete = task.group(1).lower() == "x"
                state = "Complete" if complete else "Incomplete"
                content = f'<span class="task-list" role="img" aria-label="{state}">{"✓" if complete else "○"}</span>{_inline(task.group(2), resolve_link)}'
                plain.append(_plain(task.group(2)))
            else:
                content = _inline(item, resolve_link)
                plain.append(_plain(item))
            blocks, current = item_blocks(current, base_indent)
            items.append(f"<li>{content}{blocks}</li>")
        return f"<{tag}{start_attribute}>{''.join(items)}</{tag}>", current

    while index < len(lines):
        line = lines[index]
        heading = HEADING.match(line)
        if _fence(line):
            flush_paragraph()
            block, index = fenced_block(index)
            output.append(block)
            continue
        elif line.strip() == "$$":
            flush_paragraph()
            opening_line = index + 1
            index += 1
            tex: list[str] = []
            while index < len(lines) and lines[index].strip() != "$$":
                tex.append(lines[index])
                index += 1
            if index == len(lines):
                raise DocSproutError(f"{source_name}:{opening_line}: unclosed display math block")
            value = "\n".join(tex)
            output.append(f'<div class="math-display" data-tex="{html.escape(value, quote=True)}"></div>')
            plain.extend(tex)
        elif heading:
            flush_paragraph()
            level, text = len(heading.group(1)), _plain(heading.group(2))
            identifier = heading_anchor(text)
            if identifier in seen:
                suffix = 2
                while f"{identifier}-{suffix}" in seen:
                    suffix += 1
                identifier = f"{identifier}-{suffix}"
            seen.add(identifier)
            starts.append(len(plain))
            headings.append((level, text, identifier))
            output.append(f"<h{level} id=\"{identifier}\">{_inline(heading.group(2), resolve_link)}</h{level}>")
            plain.append(text)
        elif line.startswith("> [!") and "]" in line:
            flush_paragraph()
            kind, text = line[4:].split("]", 1)
            kind = kind.strip().lower()
            if kind not in {"note", "tip", "important", "warning"}:
                raise DocSproutError(f"{source_name}:{index + 1}: unsupported admonition {kind!r}")
            message = [text.strip()]
            index += 1
            while index < len(lines) and lines[index].startswith(">"):
                message.append(lines[index][1:].strip())
                index += 1
            body = " ".join(part for part in message if part)
            output.append(f'<aside class="admonition {kind}"><strong>{kind.title()}</strong><p>{_inline(body, resolve_link)}</p></aside>')
            plain.append(_plain(body))
            continue
        elif line.lstrip().startswith(">"):
            flush_paragraph()
            quote_lines: list[str] = []
            while index < len(lines) and lines[index].lstrip().startswith(">"):
                stripped = lines[index].lstrip()
                content = stripped[1:]
                if content.startswith(" ") or content.startswith("\t"):
                    content = content[1:]
                quote_lines.append(content.rstrip())
                index += 1
            paragraphs: list[list[str]] = [[]]
            for quote_line in quote_lines:
                if quote_line.strip():
                    paragraphs[-1].append(quote_line.strip())
                elif paragraphs[-1]:
                    paragraphs.append([])
            paragraphs = [part for part in paragraphs if part]
            if paragraphs:
                body_html = "".join(f"<p>{_inline(' '.join(part), resolve_link)}</p>" for part in paragraphs)
                for part in paragraphs:
                    plain.append(_plain(" ".join(part)))
            else:
                body_html = ""
            output.append(f"<blockquote>{body_html}</blockquote>")
            continue
        elif HR.match(line):
            flush_paragraph()
            output.append("<hr>")
        elif line.strip() and index + 1 < len(lines) and DEFINITION_DESCRIPTION.match(lines[index + 1]):
            flush_paragraph()
            items: list[str] = []
            while index + 1 < len(lines) and lines[index].strip():
                description = DEFINITION_DESCRIPTION.match(lines[index + 1])
                if not description:
                    break
                term = lines[index]
                value = description.group(1)
                items.append(f"<dt>{_inline(term.strip(), resolve_link)}</dt><dd>{_inline(value, resolve_link)}</dd>")
                plain.extend((_plain(term), _plain(value)))
                index += 2
            output.append(f"<dl>{''.join(items)}</dl>")
            continue
        elif LIST.match(line) or ORDERED.match(line):
            flush_paragraph()
            list_html, index = render_list(index)
            output.append(list_html)
            continue
        elif "|" in line and index + 1 < len(lines) and TABLE_SEPARATOR.match(lines[index + 1]):
            flush_paragraph()
            headers = _table_cells(line)
            index += 2
            rows: list[list[str]] = []
            while index < len(lines) and "|" in lines[index] and lines[index].strip():
                rows.append(_table_cells(lines[index]))
                index += 1
            header_html = "".join(f"<th>{_inline(cell, resolve_link)}</th>" for cell in headers)
            body_html = "".join("<tr>" + "".join(f"<td>{_inline(cell, resolve_link)}</td>" for cell in row) + "</tr>" for row in rows)
            output.append(f'<div class="table-scroll"><table><thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table></div>')
            plain.extend(headers)
            plain.extend(cell for row in rows for cell in row)
            continue
        elif not line.strip():
            flush_paragraph()
        else:
            paragraph.append(line)
        index += 1
    flush_paragraph()
    title = next((text for level, text, _ in headings if level == 1), "Documentation")
    # Use the renderer's heading IDs, including suffixes on repeated headings.
    sections = tuple(
        {"title": text, "anchor": anchor, "text": " ".join(" ".join(plain[start + 1:end]).split())}
        for (level, text, anchor), start, end in zip(headings, starts, starts[1:] + [len(plain)])
        if level > 1
    )
    return RenderedMarkdown(
        "\n".join(output), title, tuple(headings), re.sub(r"\s+", " ", " ".join(plain)).strip(), frozenset(code_lines), sections,
    )
