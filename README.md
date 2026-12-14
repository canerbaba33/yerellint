# YerelLint

Offline localization quality checks for nested JSON string catalogs. A small Python CLI designed for maintainers of multilingual applications, including Turkish-language projects. No runtime dependencies, network requests, API keys or telemetry.

**Status:** initial prototype, v0.1.0. No adoption or external validation is claimed.

## Quick start

Requires Python 3.9 or newer. From the repository root:

```sh
python -m yerellint examples/en.json examples/tr.json
python -m yerellint examples/en.json examples/tr.json --format json --strict
python -m unittest discover -s tests -v
```

Optional local installation: `python -m pip install .` (build tools may need to be installed). The command is then `yerellint`.

## Checks

| Check | Severity |
| --- | --- |
| Missing keys, non-string leaves, empty translations | Error |
| Named placeholder count mismatch (`{name}`) | Error |
| Unicode replacement character / unpaired surrogate | Error |
| Extra keys, non-NFC text, selected invisible characters | Warning |
| Leading/trailing whitespace | Warning |

Duplicate JSON keys, malformed JSON, non-object roots and non-JSON constants are rejected as input errors. Paths use JSON Pointer escaping. Results are deterministic. Exit code 0 = pass, 1 = issues (errors, or warnings in strict mode), 2 = invalid input or I/O failure.

## Scope and limitations

Supports nested JSON objects with string leaves, not arrays, ICU MessageFormat, printf formatting, i18next double-brace placeholders, grammatical quality or automatic translation. NFC and whitespace warnings can be intentional in some locales. It cannot identify every kind of mojibake. Inputs are loaded into memory: use reasonably sized catalogs. Files are never modified. JSON reports can contain key names; avoid uploading confidential catalogs or reports to public issues.

## Continuous integration

The included workflow runs unit tests and a sample Turkish catalog check on pushes and pull requests. After publication, verify actual workflow results in GitHub Actions. No hosted CI result is claimed here.

## Contributions

Open an issue with a synthetic reproduction, then submit a focused change and regression test. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

License: [MIT](LICENSE).
