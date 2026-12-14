"""Offline localization quality checks for nested JSON string catalogs."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
import unicodedata

PLACEHOLDER = re.compile(r'(?<!\{)\{([A-Za-z_][A-Za-z0-9_.-]*)\}(?!\})')
# Excludes joiners, which are legitimate in several languages.
INVISIBLE = {'\u200b', '\u2060', '\ufeff'}

@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str


def pointer(parts):
    return '/' + '/'.join(str(p).replace('~', '~0').replace('/', '~1') for p in parts)


def pairs_to_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key!r}')
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f'non-JSON constant: {value}')


def load(path):
    with Path(path).open(encoding='utf-8-sig') as f:
        result = json.load(f, object_pairs_hook=pairs_to_object, parse_constant=invalid_constant)
    if not isinstance(result, dict):
        raise ValueError('catalog root must be a JSON object')
    return result


def flatten(obj, parts=()):
    result = {}
    for key, value in obj.items():
        pos = parts + (key,)
        if isinstance(value, dict) and value:
            result.update(flatten(value, pos))
        else:
            result[pointer(pos)] = value
    return result


def lint(source, target):
    """Compare two catalogs without modifying them. Return deterministic issues."""
    src, dst = flatten(source), flatten(target)
    issues = []
    def add(severity, code, path, message):
        issues.append(Issue(severity, code, path, message))
    for p in sorted(src.keys() - dst.keys()):
        add('error', 'missing-key', p, 'Missing translation key')
    for p in sorted(dst.keys() - src.keys()):
        add('warning', 'extra-key', p, 'Key not present in source')
    for p, value in sorted(src.items()):
        if not isinstance(value, str):
            add('error', 'source-type', p, 'Source leaf must be a string')
    for p, value in sorted(dst.items()):
        if not isinstance(value, str):
            add('error', 'target-type', p, 'Translation leaf must be a string')
            continue
        if not value.strip() and isinstance(src.get(p), str) and src[p].strip():
            add('error', 'empty', p, 'Translation is empty')
        if '\ufffd' in value or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
            add('error', 'invalid-character', p, 'Replacement character or unpaired surrogate')
        if unicodedata.normalize('NFC', value) != value:
            add('warning', 'unicode-nfc', p, 'Text is not in Unicode NFC form')
        if any(c in INVISIBLE for c in value):
            add('warning', 'invisible-character', p, 'Contains zero-width space, word joiner or BOM')
        if value != value.strip():
            add('warning', 'outer-whitespace', p, 'Leading or trailing whitespace')
        if isinstance(src.get(p), str):
            expected = Counter(PLACEHOLDER.findall(src[p]))
            actual = Counter(PLACEHOLDER.findall(value))
            if expected != actual:
                add('error', 'placeholder-mismatch', p, 'Named placeholder counts differ')
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='Reference JSON catalog')
    parser.add_argument('target', help='Translation JSON catalog')
    parser.add_argument('--format', choices=['text', 'json'], default='text')
    parser.add_argument('--strict', action='store_true', help='Fail on warnings as well as errors')
    args = parser.parse_args(argv)
    try:
        issues = lint(load(args.source), load(args.target))
    except (OSError, ValueError, RecursionError) as exc:
        print(f'yerellint: {exc}', file=sys.stderr)
        return 2
    errors = sum(i.severity == 'error' for i in issues)
    warnings = len(issues) - errors
    if args.format == 'json':
        print(json.dumps({'errors': errors, 'warnings': warnings,
                          'issues': [asdict(i) for i in issues]}, ensure_ascii=True, indent=2))
    else:
        for i in issues:
            # Escape controls in untrusted catalog keys before terminal output.
            safe_path = ascii(i.path)
            print(f'{i.severity.upper()} {i.code} {safe_path}: {i.message}')
        print(f'{errors} error(s), {warnings} warning(s)')
    return int(bool(errors or (args.strict and warnings)))
