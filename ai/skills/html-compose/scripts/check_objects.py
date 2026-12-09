#!/usr/bin/env python3
"""Check production object contracts. Structural checks only; not a semantic oracle."""
import argparse
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)
    chunks: list = field(default_factory=list)

    def has(self, cls):
        return cls in self.attrs.get('class', '').split()

    def find(self, tag=None, cls=None, direct=False, attr=None):
        result = []
        for child in self.children:
            if (tag is None or child.tag == tag) and (cls is None or child.has(cls)) and (attr is None or attr in child.attrs):
                result.append(child)
            if not direct:
                result.extend(child.find(tag, cls, attr=attr))
        return result

    def text(self):
        return (' '.join(self.chunks) + ' ' + ' '.join(c.text() for c in self.children)).strip()

class Tree(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.root = Node('document')
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {k: v or '' for k, v in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].chunks.append(data)

# root tag, required CSS classes
CONTRACTS = {
    'definitions': ('dl', 'obj-definitions'), 'comparison': ('div', 'table-scroll obj-table'),
    'cards': ('div', 'obj-grid'), 'callout': ('div', 'obj-callout'), 'steps': ('ol', 'obj-steps'),
    'checklist': ('ul', 'checklist'), 'flow': ('figure', ''), 'topology': ('figure', ''),
    'hierarchy': ('figure', ''), 'timeline': ('ol', 'obj-timeline'), 'before-after': ('div', 'obj-grid'),
    'memory': ('figure', ''), 'stepper': ('div', ''), 'bars': ('figure', ''),
    'code-compare': ('div', 'obj-grid obj-code'), 'code': ('div', 'obj-code'),
    'disclosure': ('details', ''), 'evidence': ('figure', ''), 'custom': (None, ''),
}

def inspect(source, require_objects=False):
    doc = Tree(source).root
    objects = doc.find(attr='data-object')
    errors = []
    seen = set()
    if require_objects and not objects:
        errors.append('No data-object components found')
    for n in objects:
        k = n.attrs['data-object']; sid = n.attrs.get('data-source', '').strip()
        def need(ok, message):
            if not ok:
                errors.append(f'{sid or "(missing source)"} [{k}]: {message}')
        need(bool(sid) and sid not in seen, 'data-source must be nonempty and unique')
        seen.add(sid)
        if k not in CONTRACTS:
            need(False, 'unknown object ID'); continue
        tag, classes = CONTRACTS[k]
        need(tag is None or n.tag == tag, f'expected <{tag}>')
        need(all(n.has(c) for c in classes.split()), f'required classes: {classes}')
        f = n.find
        def has_text(nodes): return bool(nodes) and all(x.text() for x in nodes)
        def code_blocks(node): return [p for p in node.find('pre') if has_text(p.find('code', direct=True))]
        if n.tag == 'figure': need(has_text(f('figcaption', direct=True)), 'missing nonempty figcaption')
        if k == 'definitions':
            terms, defs = f('dt', direct=True), f('dd', direct=True)
            need(has_text(terms) and has_text(defs), 'needs terms and definitions')
        elif k == 'comparison':
            need(n.attrs.get('role') == 'region' and n.attrs.get('tabindex') == '0' and bool(n.attrs.get('aria-label') or n.attrs.get('aria-labelledby')), 'needs named focusable region')
            need(has_text(f('caption')) and any(h.attrs.get('scope') == 'col' for h in f('th')) and bool(f('tbody')), 'needs caption, scoped column headers, body')
        elif k in ('cards', 'before-after', 'code-compare'):
            panels = f(cls='obj-panel', direct=True)
            need(len(panels) == 2 if k == 'before-after' else len(panels) >= 2, 'incorrect number of peer panels')
            for p in panels:
                need(any(x.tag in ('h2','h3','h4','h5','h6') and x.text() for x in p.children), 'panel needs heading')
                if k == 'code-compare': need(bool(code_blocks(p)), 'panel needs pre > code')
        elif k == 'callout': need(has_text(f('strong')), 'needs visible strong label')
        elif k in ('steps','timeline'):
            items = f('li', direct=True)
            need(len(items) >= 2 and has_text(items), 'needs at least two populated items')
            if k == 'timeline': need(all(i.find('time') or i.find(cls='obj-label') for i in items), 'timeline items need explicit time/order labels')
        elif k == 'checklist':
            items = f('li', direct=True)
            need(bool(items) and all(any(x.attrs.get('type') == 'checkbox' for label in i.find('label') for x in label.find('input')) for i in items), 'items need labelled native checkboxes')
        elif k == 'flow':
            flows = f('ol','obj-flow')
            items = flows[0].find('li',direct=True) if flows else []
            need(len(items) >= 2 and all(has_text(i.find(cls='obj-panel')) for i in items), 'needs two or more nodes in ordered flow')
            need(all(has_text(i.find(cls='obj-edge')) for i in items[:-1]), 'needs labels on transitions')
        elif k == 'topology': need(bool(f('svg','obj-svg') or f(attr='data-edge')), 'needs SVG or explicit HTML edges')
        elif k == 'hierarchy': need(any(t.find('ul') for t in f('ul','obj-tree')), 'needs nested tree')
        elif k == 'memory':
            grids = f('ol','obj-memory'); items = grids[0].find('li',direct=True) if grids else []
            need(bool(items) and all(has_text(i.find(cls='obj-label')) and has_text(i.find('code')) for i in items), 'slots need offset labels and values')
        elif k == 'stepper':
            controls = f(cls='obj-step-controls', direct=True); steps = f(cls='obj-step', direct=True)
            need(len(controls) == 1, 'needs one controls container')
            need(len(steps) >= 2 and all('data-step' in s.attrs and 'hidden' not in s.attrs and s.text() for s in steps), 'needs at least two visible, identified snapshots')
            need(len({s.attrs.get('data-step') for s in steps}) == len(steps), 'duplicate step IDs')
            kind = n.attrs.get('data-step-kind')
            need(kind in ('visual', 'narrative'), 'declare data-step-kind=visual or narrative')
            if kind == 'narrative':
                need(bool(n.attrs.get('data-step-reason', '').strip()), 'narrative stepper needs a specific reason')
            if kind == 'visual':
                encoding = n.attrs.get('data-encoding', '')
                need(encoding in ('graph', 'ordered', 'spatial', 'matrix'), 'declare data-encoding=graph, ordered, spatial or matrix')
                if encoding == 'matrix':
                    need(bool(n.attrs.get('data-encoding-reason', '').strip()), 'matrix requires a specific reader-task rationale')
                signatures = []
                entity_sets = []
                for step in steps:
                    views = step.find(cls='obj-state-view', attr='data-state-view')
                    need(len(views) == 1, 'each visual snapshot needs exactly one state view')
                    if not views: continue
                    entities = views[0].find(attr='data-state-entity')
                    ids = [e.attrs.get('data-state-entity', '') for e in entities]
                    need(bool(ids) and all(ids) and len(ids) == len(set(ids)), 'state view needs unique nonempty entity IDs')
                    need(all('data-state-value' in e.attrs and e.text() for e in entities), 'entities need values and visible content')
                    entity_sets.append(set(ids))
                    edge_nodes = views[0].find(attr='data-state-edge')
                    edges = [e.attrs['data-state-edge'] for e in edge_nodes]
                    if edges:
                        need(encoding == 'graph', 'reference edges require graph encoding, not a table or other text substitute')
                    if encoding == 'graph':
                        svgs = views[0].find('svg', 'obj-svg')
                        need(bool(svgs), 'graph state requires a technical SVG (not a table-only state view)')
                        for e in edge_nodes:
                            ends = e.attrs['data-state-edge'].split(':')
                            need(len(ends) == 2 and all(x in ids for x in ends), 'edge endpoints must identify entities in this snapshot')
                            need(e.tag in ('path','line','polyline') and bool(e.attrs.get('marker-end') or e.attrs.get('marker-start')) and any(e in g.find(attr='data-state-edge') for g in svgs), 'reference edge requires rendered SVG geometry and an arrow marker')
                        need(all(any(e in g.find(attr='data-state-entity') for g in svgs) for e in entities), 'graph entities must be in the SVG, not only a text table')
                    if encoding in ('ordered', 'spatial'):
                        need(bool(views[0].find('svg', 'obj-svg') or views[0].find(cls='obj-memory') or views[0].find(attr='data-spatial-layout')), 'ordered/spatial model needs actual geometric layout')
                    if encoding == 'matrix':
                        need(bool(views[0].find('table')), 'matrix state requires an actual table')
                    signatures.append((tuple(sorted((e.attrs['data-state-entity'], e.attrs.get('data-state-value','')) for e in entities)), tuple(sorted(edges))))
                need(not entity_sets or all(x == entity_sets[0] for x in entity_sets), 'entity IDs must remain stable across snapshots')
                need(len(set(signatures)) >= 2, 'visual stepper must encode a state or relationship change')
                if encoding == 'graph': need(any(edges for _, edges in signatures), 'graph trace needs at least one rendered relationship')
            if controls:
                buttons = controls[0].find('button')
                need(sorted(b.attrs.get('data-action','') for b in buttons) == ['next','prev','reset'] and all(b.text() and b.attrs.get('type') == 'button' for b in buttons), 'needs named prev/next/reset buttons')
                need(any(s.attrs.get('role') == 'status' or s.attrs.get('aria-live') == 'polite' for s in controls[0].find(attr='data-step-status')), 'needs live status')
        elif k == 'bars':
            bars = f('ol','obj-bars'); items = bars[0].find('li',direct=True) if bars else []; meters = f('meter')
            need(len(items) >= 2 and len(meters) == len(items) and all(i.find('strong') and i.find('meter') for i in items), 'needs labelled values and one meter per item')
            try:
                vals = [(float(m.attrs['min']),float(m.attrs['max']),float(m.attrs['value'])) for m in meters]
                need(bool(vals) and len({v[1] for v in vals}) == 1 and all(lo == 0 and 0 <= value <= hi and hi > 0 for lo,hi,value in vals), 'meters require common positive max, zero min, in-range values')
            except (KeyError,ValueError): need(False,'invalid meter min/max/value')
            need(all(m.attrs.get('aria-label') or m.attrs.get('aria-labelledby') for m in meters), 'meters need accessible labels')
        elif k == 'code': need(bool(code_blocks(n)) and has_text(f(cls='obj-label')), 'needs labelled pre > code')
        elif k == 'disclosure': need(bool(n.children) and n.children[0].tag == 'summary' and bool(n.children[0].text()), 'needs first-child summary')
        elif k == 'evidence': need(any(i.attrs.get('src') and i.attrs.get('alt') for i in f('img')), 'needs image src and meaningful alt')
    return len(objects), errors

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pages', nargs='+', type=Path)
    p.add_argument('--require-objects', action='store_true')
    a = p.parse_args(); failed = False
    for page in a.pages:
        count, errors = inspect(page.read_text(encoding='utf-8'), a.require_objects)
        print(f'{page}: {count} objects; {len(errors)} structural errors')
        for error in errors: print('  -', error)
        failed |= bool(errors)
    return int(failed)

if __name__ == '__main__':
    raise SystemExit(main())
