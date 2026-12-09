#!/usr/bin/env python3
"""Print only selected production contracts and gallery sections."""
import argparse
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def selected(ids):
    contracts = (ROOT/'references/components.md').read_text(encoding='utf-8')
    gallery = (ROOT/'assets/components.html').read_text(encoding='utf-8')
    for name in dict.fromkeys(ids):
        if not re.fullmatch(r'[a-z-]+', name):
            raise ValueError(f'Invalid component: {name}')
        row = next((line for line in contracts.splitlines() if line.startswith(f'| `{name}` |')), None)
        if row is None:
            raise ValueError(f'Unknown component: {name}')
        # Gallery sections have unique heading IDs; use the next example as a boundary.
        start = re.search(r'<section\b[^>]*aria-labelledby="example-'+re.escape(name)+r'"[^>]*>', gallery)
        if not start:
            raise ValueError(f'Missing gallery section: {name}')
        end = re.search(r'<section\b[^>]*aria-labelledby="example-[a-z-]+"', gallery[start.end():])
        stop = start.end()+end.start() if end else gallery.index('</main>', start.end())
        fragment = gallery[start.start():stop].strip()
        # Last outer section close (custom may include a nested section).
        fragment = fragment[:fragment.rindex('</section>')+len('</section>')]
        yield row+'\n'+fragment

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',nargs='*')
    p.add_argument('--calculator',action='store_true',help='Include calculator and browser-case quickstart, excluding maintenance example')
    a=p.parse_args()
    if not a.ids and not a.calculator: p.error('Specify component IDs or --calculator')
    try:
        parts=list(selected(a.ids)) if a.ids else []
        if a.calculator:
            quickstart=(ROOT/'references/calculator-quickstart.md').read_text(encoding='utf-8')
            parts.append(quickstart.split('\n## Worked example',1)[0].strip())
        print('\n\n'.join(parts))
    except ValueError as e: p.exit(1, f'{e}\n')
if __name__=='__main__': main()
