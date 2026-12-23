#!/usr/bin/env python3
"""Check relative links in Markdown without fetching remote resources. Python 3.10+."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

FENCE = re.compile(r'^[ ]{0,3}([~' + chr(96) + r']{3,})')
INLINE = re.compile(r'(?<!\\)\]\(\s*(?:<([^>]+)>|((?:[^\s()\\]|\\.|\([^()]*\))+))(?:\s+"[^"]*")?\s*\)')
REFERENCE = re.compile(r'^[ ]{0,3}\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))')
CODE = re.compile('(' + chr(96) + '+).*?\\1')


def links(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}' + re.escape(fence[0]) + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
            continue
        start = FENCE.match(line)
        if start and len(set(start[1])) == 1:
            fence = start[1]
            continue
        if line.startswith(('    ', '\t')):
            continue
        line = CODE.sub('', line)
        for pattern in (INLINE, REFERENCE):
            for match in pattern.finditer(line):
                yield number, match[1] or match[2]


def check(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Pass a directory')
    findings = []
    pages = checked = 0
    for file in sorted(root.rglob('*')):
        rel = file.relative_to(root)
        if file.suffix.lower() not in ('.md', '.markdown') or file.is_symlink():
            continue
        if set(rel.parts) & {'.git', 'node_modules', '.venv'} or not file.is_file():
            continue
        pages += 1
        for number, raw in links(file.read_text(encoding='utf-8-sig')):
            if raw.startswith(('/', '#', '?')) or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', raw):
                continue
            checked += 1
            try:
                path = unquote(urlsplit(raw).path, errors='strict')
                path = re.sub(r'\\([ ()])', r'\1', path)
                candidate = (file.parent / path).resolve()
                if not candidate.is_relative_to(root):
                    reason = 'outside-root'
                elif not candidate.exists():
                    reason = 'missing'
                else:
                    continue
            except (OSError, ValueError, RuntimeError):
                reason = 'invalid-path'
            findings.append(dict(file=rel.as_posix(), line=number, reason=reason,
                                 target=raw.split('?')[0].split('#')[0]))
    if not pages:
        raise ValueError('No Markdown files found')
    return dict(pages=pages, checked=checked, findings=findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        result = check(args.root)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for row in result['findings']:
            print('{file}:{line} [{reason}] {target}'.format(**row))
        print('{} pages, {} paths, {} findings'.format(result['pages'], result['checked'], len(result['findings'])))
    return int(bool(result['findings']))


if __name__ == '__main__':
    raise SystemExit(main())
