# Upgrade DocSprout

## Update a 1.x site

```bash
python -m pip install --upgrade "https://github.com/ikelaiah/docsprout/archive/refs/tags/v1.21.1.zip"
docsprout check
docsprout audit
docsprout build
```

Keep your existing Markdown and configuration. Restart any running preview.
If you use the reusable Pages workflow, update its pin to `@v1.21.1`.
Review [changes by release](https://github.com/ikelaiah/docsprout/releases).

## DocKit to DocSprout (1.x rebrand)

Use the `docsprout` command. Existing `docs/dockit.json` still works.
To adopt the new name, rename it to `docs/docsprout.json`. Keep only one
of these files. Run `docsprout doctor` to check the result.

## Older projects

For 0.x sites and earlier configuration formats, follow the
[archived migration steps](https://github.com/ikelaiah/docsprout/blob/v1.11.0/docs/migration.md).
