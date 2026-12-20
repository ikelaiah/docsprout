# 🌱 DocSprout

[![CI](https://github.com/ikelaiah/docsprout/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ikelaiah/docsprout/actions/workflows/ci.yml?query=branch%3Amain) [![Docs](https://img.shields.io/website?url=https%3A%2F%2Fikelaiah.github.io%2Fdocsprout%2F1.11.0%2F&label=docs)](https://ikelaiah.github.io/docsprout/1.11.0/) [![Latest release](https://img.shields.io/github/v/release/ikelaiah/docsprout?display_name=tag&sort=semver)](https://github.com/ikelaiah/docsprout/releases/latest) [![Python 3.10–3.14](https://img.shields.io/badge/python-3.10%E2%80%933.14-3776AB?logo=python&logoColor=white)](https://github.com/ikelaiah/docsprout/blob/main/docs/qualification.md#supported-python-versions) [![License: MIT](https://img.shields.io/github/license/ikelaiah/docsprout)](https://github.com/ikelaiah/docsprout/blob/main/LICENSE)

![DocSprout banner — Build documentation people can use.](docs/assets/docsprout-banner.svg)

**Grow polished documentation from Markdown.**

Turn a project's README and Markdown guides into a searchable website. Readers
can search it offline, enlarge diagrams, choose a theme and switch between
published releases.

## 🚀 Make your first site in about 10 minutes

You need Python 3.10–3.14 and internet access for installation.

Open a terminal in your project's top-level folder—the folder that normally
contains files such as `README.md`, `src/` or `.git/`—and run:

```bash
python -m pip install "https://github.com/ikelaiah/docsprout/archive/refs/tags/v1.11.0.zip"
docsprout init
docsprout serve
```

Open the [local preview at 127.0.0.1:8000](http://127.0.0.1:8000/). Look
for your project name above the navigation. Edit a sentence in your README or
a published page under `docs/` and save it. The browser refreshes automatically
and keeps your section in view. If an edit breaks the build, the preview
shows the error alongside the last working page. Press `Ctrl+C` to stop the server.

You can stop here, or add your first page in the same project.

### The mental model from here on

Commands perform actions. Configuration describes intent. There are no
DocSprout commands for editing pages, sections or themes. Edit your Markdown
for content and use the two configuration files for the rest.

```text
docs/
├── docsprout.json   # project name and colours
├── layout.json      # navigation order; layout.md is also supported
└── index.md         # only for a project with no existing documentation
```

`init` preserves existing Markdown. It lists the root README and guides under
`docs/` in a new navigation layout. After that, you choose what to publish by
editing the layout. The beginner guide walks through adding a **Quick start**
page and finding it in the preview. [Your first DocSprout site](docs/beginners-guide.md)

## 🌐 Publish with GitHub Pages in one command

When this is a Git repository and you are ready to publish, run:

```bash
docsprout github-pages
git add .
git commit -m "Add DocSprout documentation"
git push
```

DocSprout safely creates missing documentation configuration and a pinned
GitHub Pages workflow at `.github/workflows/docsprout-pages.yml`. It does not
commit or push; those remain your decisions. Enable GitHub Pages with **GitHub
Actions** once in the repository settings, then a push to the repository's
default branch publishes the site. See [GitHub Pages in one
command](docs/github-pages.md#github-pages-in-one-command) for updates,
existing projects and advanced historical publishing.

## 🧭 Choose what you want to do next

| Your goal | Read this |
| --- | --- |
| Build static files or an offline ZIP | [Build and inspect your site](docs/building.md) |
| Add DocSprout to an existing repository | [Add to an existing repository](docs/existing-repository.md) |
| Run checks in CI or deploy elsewhere | [Checks in CI and CD](docs/ci-cd.md) |
| Learn how to write useful documentation | [Write documentation people can use](docs/writing-great-docs.md) |
| Add pages and navigation | [Configuration](docs/configuration.md) |
| Add richer content | [Authoring recipes](docs/authoring-recipes.md) |
| Find likely publication mistakes | [Audit your documentation](docs/audit.md) |
| Change colours, themes or home-page presentation | [Themes](docs/themes.md) and [customize the home page](docs/homepage-recipes.md) |
| Publish with the recommended path | [GitHub Pages in one command](docs/github-pages.md#github-pages-in-one-command) |
| Keep documentation for older releases | [GitHub Pages: historical site](docs/github-pages.md#historical-site-for-versioned-projects) |
| Fix a failing command | [Troubleshooting](docs/troubleshooting.md) |
| Find out what is tested and supported | [Qualification evidence](docs/qualification.md) |
| Understand an unfamiliar term | [Glossary](docs/glossary.md) |

## ✨ Five promises

- **Easy to use.** Short commands take a project from Markdown to preview,
  checks, audit and publication.
- **Easy to learn.** The beginner path explains the mental model and the next
  useful edit without hiding decisions in a generator.
- **Easy to look good.** Responsive, keyboard-friendly Classic, Paper,
  E-ink and Glassmorphic sites work with local assets and no custom
  CSS required, and one brand colour becomes a contrast-proven theme.
- **Easy to create from existing repositories.** `init` preserves Markdown,
  discovers ordinary and Pascal-shaped projects, and creates only missing
  configuration.
- **Easy to maintain.** Explicit navigation, machine contracts, release
  checks and pinned Pages workflows keep ownership visible.

Your repository keeps its Markdown, navigation, project identity and release
tags. DocSprout supplies the renderer and shared website machinery. You should
not need to copy its CSS or JavaScript into your project.

## 🚫 What it does not do

DocSprout does not read source code and invent API documentation. For Free
Pascal API extraction, use [PasWeave](https://github.com/ikelaiah/pasweave) to
produce Markdown, then let DocSprout combine that Markdown with your
handwritten guides.

## 📝 Already have documentation?

You do not need to rewrite it. Keep the Markdown files you have, add the small
configuration files around them, and introduce explicit navigation gradually.
See [Configuration](docs/configuration.md) for the supported files and the
explicit root-README entry.

### Upgrading from DocKit

DocSprout is the new name for the 1.x builder released as DocKit. Your existing
project keeps working:

- `dockit-fp` remains a deprecated console-script alias and
  `python -m dockit_fp` remains a deprecated module entry point for at least
  one minor release; use `docsprout` and `python -m docsprout` instead. The
  aliases, the `docs/dockit.json` filename, the `.dockit-fp-site` marker and
  the managed `dockit-pages.yml` path are scheduled for removal in v2.0.0.
- Existing `docs/dockit.json` files keep loading. New projects create
  `docs/docsprout.json`; never keep both, because the ambiguity is an error.
- Managed `dockit-pages.yml` workflows are recognised and updated in place.
- The `--dk-*` CSS tokens are unchanged.

See [Migration](docs/migration.md#dockit-to-docsprout-1x-rebrand) for the full
list.

## 🛠️ Working on DocSprout itself

Run the complete test suite from this repository:

```bash
python -m unittest discover -s tests -t . -v
```

Project design details live in [Architecture](docs/architecture.md), and major
decisions are recorded in [docs/decisions](docs/decisions/).

DocSprout is released under the MIT licence.
