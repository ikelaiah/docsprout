# Audit your documentation

Before publishing, run:

```bash
docsprout audit
```

`check` asks, **“Can DocSprout safely build this site?”** `audit` asks, **“What
objective documentation problems should I fix?”** Run `check` after changing
configuration or navigation; use this guide for the audit rules and report
formats. Audit is read-only: it never rewrites Markdown, navigation or
configuration.

## Open the dashboard

Run `docsprout audit --report` and open `build/audit.html`. Start with
errors, then review warnings. Each finding shows the file, line when
available and a suggested fix. Run the command again to refresh the page
on disk, then reload your browser.

Add `--writing` for editorial suggestions. The report also lists unpublished
filenames, so keep it private. It works offline and leaves your site's
default output folder untouched.

## Read the report

Errors describe public links, anchors or local assets that cannot work in the
published site. Warnings point out a small number of likely accessibility or
structure mistakes. Warnings do not fail the default command:

```bash
docsprout audit --strict
```

Use `--strict` in a CI job when warnings should also block publication. The
exit status is `0` for a successful audit under the selected policy, `1` for
findings that fail that policy, and `2` for command or configuration errors.

For tools and CI systems, request deterministic JSON:

```bash
docsprout audit --format json
```

The JSON report is a versioned machine contract: it begins with
`"schema_version": 1` and then reports `pages`, `errors`, `warnings` and the
ordered `findings` array. See [Machine-readable contracts](https://github.com/ikelaiah/docsprout/blob/main/docs/machine-contracts.md).

## Review your writing

Run `docsprout audit --writing` before your final read-through. Each
suggestion includes a file and line number. These checks are optional.

| Warning | Try this edit |
| --- | --- |
| DK105 · Vague link such as “click here” | Name the task, for example “Download the sample project”. |
| DK106 · Generic image description such as “diagram” | Explain what changes between the first step and the last. |
| DK107 · Over 500 words between headings | Add a subheading where a new task begins. |

The word count estimates whitespace-separated words, including the heading.
Code blocks and display math are skipped. Keep a long section together if
splitting it would interrupt a worked example. Use `--writing --strict` only
when you want these warnings to fail a check. The default audit is unchanged.

## What is checked

Audit uses the same configured navigation, root `README.md` handling and
heading IDs as the builder. A Markdown file that exists but is excluded from
`layout.json` is only reported when a published page links to it; drafts are
otherwise intentionally quiet.
Links and images inside inline code, inline math, fenced code or display math
are treated as literal content, including when inline spans continue across
several lines of one paragraph.

| Code | Severity | Meaning |
| --- | --- | --- |
| DK001 | error | Local Markdown page link has no target. |
| DK002 | error | Link points to an existing Markdown file that is not published. |
| DK003 | error | Same-page or cross-page heading anchor is missing. |
| DK004 | error | Local image or asset is missing or outside supported documentation paths. |
| DK005 | error | Local link attempts to escape documentation paths. |
| DK101 | warning | Markdown image has empty alternative text. |
| DK102 | warning | Heading levels skip an intermediate level. |
| DK103 | warning | Two headings share the same anchor text; published anchors receive a numeric suffix. |
| DK104 | warning | The configured accent fails WCAG AA contrast on light pages; the built site substitutes a verification-safe link colour. |

Local Markdown assets are published under the generated site's content assets
directory. External `http:`, `https:` and `mailto:` URLs are accepted but never
network-checked; offline, deterministic builds remain the default.

## A small CI gate

Keep the buildability gate and choose the audit policy deliberately:

```bash
docsprout check
docsprout audit --strict --format json
```

Start by fixing errors. Treat warnings as prompts to inspect the document, not
as a writing-style score.
