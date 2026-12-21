# Commands

Run commands from the project folder or use `--root PATH`.
Run `docsprout COMMAND --help` for the options of one command.

| Command | Result |
| --- | --- |
| `docsprout init` | Create missing configuration and discover pages. |
| `docsprout serve` | [Preview changes](../building.md#preview-while-you-write) as you save. |
| `docsprout check` | Validate a build without keeping the output. |
| `docsprout audit` | [Find broken links](../audit.md) and missing images. Add `--report` for an HTML dashboard. |
| `docsprout doctor` | Diagnose setup and release problems. |
| `docsprout build` | Write the site to `build/docs-site`. Add `--manual` for a printable book. |
| `docsprout github-pages` | Create a [publication workflow](../github-pages.md). |
| `docsprout check-release` | Validate release references. |
| `docsprout build-all` | Build [every listed release](../historical-docs.md) from Git. |

## Before publishing

```bash
docsprout check
docsprout audit --strict
```

Both commands return zero on success. Strict mode also fails on warnings.
